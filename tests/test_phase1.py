"""Offline unit tests. All upstream HTTP responses here are explicitly mocked."""
import asyncio
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, ConfigError
from app.main import create_app
from app.services.iai import IAIService, ServiceError, parse_flavor


def settings(**values):
    return Settings(api_key="unit-test-secret", **values)


def run(coro):
    return asyncio.run(coro)


def test_dotenv_legacy_and_process_precedence(tmp_path):
    path = tmp_path / ".env"
    path.write_text("IAI_API_KEY=file-secret\nIAI_MODEL_ID=azure_gpt4o\n", encoding="utf-8")
    config = Settings.load(path, {"LLM_API_KEY": "process-secret"})
    assert config.api_key.get_secret_value() == "process-secret"
    assert config.model == "azure_gpt4o"
    assert "process-secret" not in repr(config)


@pytest.mark.parametrize("key,code", [("", "missing_key"), ("   ", "missing_key")])
def test_missing_key(key, code):
    with pytest.raises(ConfigError) as error:
        Settings(api_key=key).require_key()
    assert error.value.code == code


def test_missing_model():
    with pytest.raises(ConfigError) as error:
        settings().require_model()
    assert error.value.code == "missing_model"


def test_config_rejects_other_destination():
    with pytest.raises(ConfigError):
        Settings.load(environ={"LLM_BASE_URL": "https://example.com", "LLM_API_KEY": "secret"}, env_file=None)


def test_health_needs_no_key_or_network():
    client = TestClient(create_app(Settings()))
    assert client.get("/health").json() == {"status": "ok", "phase": 1}


def test_models_local_route_and_safe_missing_key():
    client = TestClient(create_app(Settings()))
    # TestClient is permitted for offline tests; real route remains loopback-only.
    response = client.get("/api/models")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "missing_key"


def test_models_parsing_discards_unneeded_private_fields():
    def upstream(request):
        assert request.method == "GET"
        assert str(request.url).endswith("/aihub/v1/models")
        return httpx.Response(200, json={"data": [{"id": "azure_gpt4o", "owner_email": "private"}]})

    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            result = await IAIService(settings(), client).models()
        assert result["data"] == [{"id": "azure_gpt4o", "name": "azure_gpt4o"}]
        assert "owner_email" not in json.dumps(result)
    run(scenario())


def test_models_falls_back_only_on_405():
    methods = []
    def upstream(request):
        methods.append(request.method)
        return httpx.Response(405) if request.method == "GET" else httpx.Response(200, json={"data": []})

    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            result = await IAIService(settings(), client).models()
        assert methods == ["GET", "POST"]
        assert result["method"] == "POST"
    run(scenario())


@pytest.mark.parametrize("status,code", [(401, "authentication"), (403, "permission"),
    (404, "not_found"), (429, "rate_limit"), (500, "upstream"), (503, "upstream")])
def test_http_errors_are_safe_and_not_retried(status, code):
    calls = []
    def upstream(request):
        calls.append(request)
        return httpx.Response(status, text="unit-test-secret private upstream response")
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            with pytest.raises(ServiceError) as error:
                await IAIService(settings(), client).models()
        assert error.value.code == code
        assert "unit-test-secret" not in str(error.value)
        assert len(calls) == 1
    run(scenario())


@pytest.mark.parametrize("exception,code", [(httpx.ConnectError, "network"), (httpx.ReadTimeout, "timeout")])
def test_transport_errors(exception, code):
    def upstream(request):
        raise exception("unit-test-secret", request=request)
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            with pytest.raises(ServiceError) as error:
                await IAIService(settings(), client).models()
        assert error.value.code == code
        assert "unit-test-secret" not in str(error.value)
    run(scenario())


@pytest.mark.parametrize("body", [b"not json", b'{"data":null}', b'{"data":[{"id":3}]}'])
def test_bad_models_response(body):
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=body))) as client:
            with pytest.raises(ServiceError):
                await IAIService(settings(), client).models()
    run(scenario())


def test_chat_parses_content_usage_and_model():
    def upstream(request):
        payload = json.loads(request.content)
        assert payload["model"] == "azure_gpt4o"
        assert "response_format" not in payload
        return httpx.Response(200, json={"model": "actual-gpt", "choices": [{"message": {"content": "測試回答"}}], "usage": {"total_tokens": 10}})
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            result = await IAIService(settings(model="azure_gpt4o"), client).chat("請回答")
        assert result["text"] == "測試回答"
        assert result["usage"]["total_tokens"] == 10
        assert result["response_model"] == "actual-gpt"
    run(scenario())


@pytest.mark.parametrize("body", [{"choices": []}, {"choices": [{"message": {"content": None}}]}, {"choices": [{"message": {"content": "partial"}, "finish_reason": "length"}]}])
def test_invalid_or_truncated_chat(body):
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=body))) as client:
            with pytest.raises(ServiceError):
                await IAIService(settings(model="azure_gpt4o"), client).chat("測試")
    run(scenario())


def test_strict_json_flavor():
    assert parse_flavor('{"name":"Gin & Tonic","flavor":"清爽","ingredients":["Gin","Tonic Water"]}').name == "Gin & Tonic"


@pytest.mark.parametrize("text", ['```json\n{}\n```', '說明{}', '{"name":1,"flavor":"x","ingredients":[]}', '{"name":"x","flavor":"x","ingredients":["Gin"],"extra":true}'])
def test_json_rejects_fences_wrong_types_and_extra_fields(text):
    with pytest.raises(ServiceError):
        parse_flavor(text)


def test_redirect_is_not_followed():
    calls = []
    def upstream(request):
        calls.append(str(request.url))
        return httpx.Response(302, headers={"location": "https://example.com"})
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            with pytest.raises(ServiceError):
                await IAIService(settings(), client).models()
        assert len(calls) == 1
    run(scenario())


def test_oversize_response_is_rejected():
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b'x' * 1_048_577))) as client:
            with pytest.raises(ServiceError) as error:
                await IAIService(settings(), client).models()
        assert error.value.code == "response_size"
    run(scenario())


def test_health_and_model_route_do_not_return_secrets(monkeypatch):
    async def mock_models(self):
        return {"data": [{"id": "azure_gpt4o", "name": "azure_gpt4o"}], "method": "GET", "http_status": 200, "attempts": [{"method": "GET", "status": 200}], "elapsed_seconds": 0.01}
    monkeypatch.setattr(IAIService, "models", mock_models)
    client = TestClient(create_app(settings()))
    response = client.get("/api/models")
    assert response.status_code == 200
    assert "unit-test-secret" not in response.text
    assert response.json()["data"][0]["id"] == "azure_gpt4o"


def test_remote_models_route_is_denied():
    async def scenario():
        transport = httpx.ASGITransport(app=create_app(settings()), client=("198.51.100.2", 1234))
        async with httpx.AsyncClient(transport=transport, base_url="http://local") as client:
            result = await client.get("/api/models")
        assert result.status_code == 403
    run(scenario())


@pytest.mark.parametrize("model", ["Furen-max", "Furen-large", "Furen-std", "azure_gpt4o"])
def test_probe_accepts_any_available_model_id(model):
    from scripts.probe_iai import require_available_model
    require_available_model(model, {"data": [{"id": model}]})


def test_probe_rejects_unlisted_model():
    from scripts.probe_iai import require_available_model
    with pytest.raises(ConfigError) as error:
        require_available_model("unknown", {"data": [{"id": "Furen-std"}]})
    assert error.value.code == "model_unavailable"


def test_probe_chat_requires_real_listing(monkeypatch, tmp_path):
    from scripts import probe_iai
    monkeypatch.setattr(probe_iai, "EVIDENCE", tmp_path)
    monkeypatch.setattr(Settings, "load", classmethod(lambda cls: settings(model="azure_gpt4o")))
    with pytest.raises(ConfigError) as error:
        run(probe_iai.probe("chat", "azure_gpt4o"))
    assert error.value.code == "models_required"


def test_model_text_and_logs_redact_key(caplog):
    async def scenario():
        body = {"choices": [{"message": {"content": "回應 unit-test-secret"}}]}
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=body))) as client:
            with caplog.at_level("INFO", logger="bartender.iai"):
                result = await IAIService(settings(model="azure_gpt4o"), client).chat("測試")
        assert "unit-test-secret" not in json.dumps(result)
        assert "unit-test-secret" not in caplog.text
    run(scenario())


def test_post_failure_after_405_stops():
    methods = []
    def upstream(request):
        methods.append(request.method)
        return httpx.Response(405 if request.method == "GET" else 403)
    async def scenario():
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream)) as client:
            with pytest.raises(ServiceError) as error:
                await IAIService(settings(), client).models()
        assert methods == ["GET", "POST"]
        assert error.value.attempts == [{"method": "GET", "status": 405}, {"method": "POST", "status": 403}]
    run(scenario())


def test_json_probe_requires_successful_chat(monkeypatch, tmp_path):
    from scripts import probe_iai
    monkeypatch.setattr(probe_iai, "EVIDENCE", tmp_path)
    monkeypatch.setattr(Settings, "load", classmethod(lambda cls: settings(model="azure_gpt4o")))
    (tmp_path / "models_latest.json").write_text(json.dumps({"source": "real_iai_api", "status": "passed", "data": [{"id": "azure_gpt4o"}]}))
    with pytest.raises(ConfigError) as error:
        run(probe_iai.probe("json", "azure_gpt4o"))
    assert error.value.code == "chat_required"


def test_capture_incomplete_preserves_raw_text_for_experiment():
    async def scenario():
        body = {"choices": [{"message": {"content": "截斷的測試原文"}, "finish_reason": "length"}]}
        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=body))) as client:
            result = await IAIService(settings(model="Furen-std"), client).chat("測試", capture_incomplete=True)
        assert result["text"] == "截斷的測試原文"
        assert not result["complete"]
    run(scenario())


@pytest.mark.parametrize("payload", [[], {"source": "real_iai_api", "status": "passed", "data": None}])
def test_malformed_local_model_evidence_fails_safely(monkeypatch, tmp_path, payload):
    from scripts import probe_iai
    monkeypatch.setattr(probe_iai, "EVIDENCE", tmp_path)
    (tmp_path / "models_latest.json").write_text(json.dumps(payload))
    with pytest.raises(ConfigError) as error:
        probe_iai.load_model_listing()
    assert error.value.code == "models_required"
