"""Offline experiment-validation tests; no real school API calls."""
import asyncio
import json

from scripts.compare_iai_models import assess, compare, CANDIDATES, USER_PROMPT
from app.config import Settings
from app.services.iai import ServiceError


def recipe():
    return {"name": "琴酒氣泡特調", "recipe_type": "創意特調", "flavor": "清爽微酸，帶有琴酒香氣。",
            "ingredients": [{"name": "Gin", "amount": 45, "unit": "ml"},
                            {"name": "Tonic Water", "amount": 120, "unit": "ml"}],
            "steps": ["加入冰塊，倒入材料並輕輕攪拌。"], "glass": "高球杯", "ice": "冰塊"}


def test_valid_recipe_requires_human_quality_review():
    result = assess(json.dumps(recipe(), ensure_ascii=False))
    assert result["json_valid"] and result["pydantic_valid"]
    assert result["material_check"]["passed"]
    assert result["chinese_quality"] == "pending_human_review"
    assert result["recipe_reasonableness"] == "pending_human_review"


def test_unknown_and_excess_ingredients_rejected_by_material_check():
    data = recipe()
    data["ingredients"] += [{"name": "Vodka", "amount": 20, "unit": "ml"}, {"name": "Gin", "amount": 30, "unit": "ml"}]
    result = assess(json.dumps(data))
    assert result["pydantic_valid"]
    assert result["material_check"]["unknown"] == ["Vodka"]
    assert "Gin" in result["material_check"]["exceeds_available"]
    assert not result["material_check"]["passed"]


def test_fence_is_recorded_and_not_silently_removed():
    result = assess('```json\n' + json.dumps(recipe()) + '\n```')
    assert result["has_code_fence"]
    assert not result["json_valid"]
    assert not result["pydantic_valid"]


def test_missing_required_ingredient_and_extra_schema_field():
    data = recipe()
    data["ingredients"] = [data["ingredients"][0]]
    result = assess(json.dumps(data))
    assert result["material_check"]["missing_required"] == ["Tonic Water"]
    data["extra"] = "not allowed"
    assert not assess(json.dumps(data))["pydantic_valid"]


def test_wrong_schema_does_not_echo_validation_input():
    data = recipe()
    data["steps"] = "secret input"
    result = assess(json.dumps(data))
    assert result["json_valid"] and not result["pydantic_valid"]
    assert "secret input" not in json.dumps(result)


def test_three_models_use_identical_prompt_and_no_retries():
    calls, saved = [], []
    class FakeService:
        def __init__(self, config):
            self.model = config.model
        async def chat(self, prompt, **kwargs):
            calls.append((self.model, prompt, kwargs))
            return {"text": json.dumps(recipe()), "http_status": 200, "elapsed_seconds": 1, "usage": None, "complete": True}
    result = asyncio.run(compare(Settings(api_key="test-secret"), saved.append, FakeService))
    assert [c[0] for c in calls] == list(CANDIDATES)
    assert all(c[1] == USER_PROMPT for c in calls)
    assert all(c[2] == {"capture_incomplete": True} for c in calls)
    assert len(saved) == 3 and result["all_three_completed"]


def test_auth_error_stops_remaining_models_and_saves_error():
    calls, saved = [], []
    class FakeService:
        def __init__(self, config):
            calls.append(config.model)
        async def chat(self, prompt, **kwargs):
            raise ServiceError("authentication", "金鑰無效", upstream_status=401)
    result = asyncio.run(compare(Settings(api_key="test-secret"), saved.append, FakeService))
    assert len(calls) == 1 and len(saved) == 1
    assert saved[0]["http_status"] == 401
    assert not result["all_three_completed"]


def test_json_failure_still_compares_other_models_once():
    calls, saved = [], []
    class FakeService:
        def __init__(self, config):
            self.model = config.model
        async def chat(self, prompt, **kwargs):
            calls.append(self.model)
            return {"text": "不是 JSON", "http_status": 200, "complete": True}
    result = asyncio.run(compare(Settings(api_key="test-secret"), saved.append, FakeService))
    assert len(calls) == 3 and result["all_three_completed"]
    assert all(r["status"] == "validation_failed" for r in saved)


def test_incomplete_output_retained_but_not_passed():
    saved = []
    class FakeService:
        def __init__(self, config):
            pass
        async def chat(self, prompt, **kwargs):
            return {"text": json.dumps(recipe()), "http_status": 200, "complete": False, "finish_reason": "length"}
    asyncio.run(compare(Settings(api_key="test-secret"), saved.append, FakeService))
    assert len(saved) == 3
    assert all(r["status"] == "validation_failed" and r["text"] for r in saved)
