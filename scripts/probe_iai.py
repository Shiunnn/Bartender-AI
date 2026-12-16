"""Explicit live API probes. One stage per invocation; no mock or paid retries."""
import argparse
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import Settings, ConfigError
from app.services.iai import IAIService, ServiceError, SYSTEM, parse_flavor

CHAT_PROMPT = "請用一句話介紹 Gin & Tonic 的主要風味特色。"
JSON_PROMPT = ('只輸出一個有效 JSON 物件，不要 Markdown 或其他說明。'
               '欄位必須且只能是 name（字串）、flavor（台灣繁體中文的風味描述字串）、'
               'ingredients（字串陣列）。name 必須為 "Gin & Tonic"，'
               'ingredients 必須為 ["Gin", "Tonic Water"]。')
EVIDENCE = ROOT / "outputs" / "phase1"


def load_model_listing():
    """Use existing actual API evidence; never issue another query implicitly."""
    try:
        path = EVIDENCE / "models_latest.json"
        if path.stat().st_size > 1_048_576:
            raise ValueError
        listing = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(listing, dict) or listing.get("source") != "real_iai_api" or listing.get("status") != "passed":
            raise ValueError
        if not isinstance(listing.get("data"), list) or len(listing["data"]) > 500:
            raise ValueError
        ids = [item["id"] for item in listing["data"]]
        if not all(isinstance(model_id, str) for model_id in ids):
            raise ValueError
        return listing
    except (OSError, ValueError, KeyError, TypeError):
        raise ConfigError("models_required", "缺少成功的真實模型清單證據，請保留既有 models_latest.json。") from None


def require_available_model(model, listing):
    if model not in [item["id"] for item in listing["data"]]:
        raise ConfigError("model_unavailable", "指定 Model ID 不在既有實際清單內，未送出對話。")


async def probe(step, model):
    config = Settings.load()
    service = IAIService(config)
    if step == "models":
        report = await service.models()
        report["source"] = "real_iai_api"
        report["response_format"] = "JSON object with data array; only id/name retained"
        report["endpoint"] = config.base_url + "/v1/models"
        report["note"] = "清單僅證明帳號可用 ID；模型用途需依官方資料確認，不依 GPT 字樣過濾。"
        return report

    model = model or config.model
    if not model:
        raise ConfigError("missing_model", "請設定 LLM_MODEL 或用 --model 指定清單中適用的 iAI 文字模型 ID。")
    require_available_model(model, load_model_listing())
    if step == "json":
        try:
            chat = json.loads((EVIDENCE / "chat_latest.json").read_text(encoding="utf-8-sig"))
            if chat.get("status") != "passed" or chat.get("requested_model") != model:
                raise ValueError
        except (OSError, ValueError):
            raise ConfigError("chat_required", "請先對同一個 iAI 模型成功執行 --step chat，再測試 JSON。") from None
    service = IAIService(config.model_copy(update={"model": model}))
    prompt = CHAT_PROMPT if step == "chat" else JSON_PROMPT
    report = await service.chat(prompt)
    report.update(source="real_iai_api", method="POST", endpoint=config.base_url + "/v1/chat/completions",
                  system_prompt=SYSTEM, user_prompt=prompt)
    if step == "json":
        report["has_code_fence"] = "```" in report["text"]
        try:
            json.loads(report["text"])
            report["valid_json"] = True
        except ValueError:
            report["valid_json"] = False
        report["extra_explanation"] = "none" if report["valid_json"] else "invalid_json_or_extra_text"
        report["native_json_mode"] = "not_verified"
        report["structured_outputs"] = "not_verified"
        try:
            parsed = parse_flavor(report["text"])
            report["validated_json"] = parsed.model_dump()
            report["expected_values_match"] = parsed.name == "Gin & Tonic" and parsed.ingredients == ["Gin", "Tonic Water"]
            report["status"] = "passed" if report["expected_values_match"] else "failed"
        except ServiceError as error:
            report["status"] = "failed"
            report["validation_error"] = {"code": error.code, "message": str(error)}
    return report


def main():
    parser = argparse.ArgumentParser(description="iAI 真實 API 分步驗證；金鑰只從本機環境讀取。")
    parser.add_argument("--step", choices=["models", "chat", "json"], required=True)
    parser.add_argument("--model", default="", help="可用的 iAI 文字模型 ID，不能填 API Key")
    args = parser.parse_args()
    try:
        report = asyncio.run(probe(args.step, args.model))
        report.setdefault("status", "passed")
    except (ConfigError, ServiceError) as error:
        report = {"status": "failed", "source": "live_probe_attempt", "error": {
            "code": error.code, "message": str(error), "http_status": error.upstream_status},
            "method": getattr(error, "method", None), "endpoint": getattr(error, "endpoint", None),
            "attempts": getattr(error, "attempts", None)}
    except Exception:
        # Unhandled tracebacks could contain provider response/configuration data.
        report = {"status": "failed", "source": "live_probe_attempt", "error": {
            "code": "unexpected", "message": "測試工具未能完成，未輸出例外原文；請檢查環境與相依套件。"}}
    now = datetime.now(timezone.utc)
    report.update(step=args.step, recorded_at=now.isoformat())
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    # New attempt kept separately; latest success is only updated on success.
    path = EVIDENCE / (now.strftime("%Y%m%dT%H%M%S%fZ") + "_" + args.step + ".json")
    text = json.dumps(report, ensure_ascii=False, indent=2)
    path.write_text(text + "\n", encoding="utf-8")
    if report["status"] == "passed":
        (EVIDENCE / (args.step + "_latest.json")).write_text(text + "\n", encoding="utf-8")
    elif args.step in {"models", "chat"}:
        # A failed refresh must not authorize later probes with a stale success.
        for name in (["models", "chat"] if args.step == "models" else ["chat"]):
            (EVIDENCE / (name + "_latest.json")).unlink(missing_ok=True)
    print(text)
    print("證據檔：" + str(path))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
