"""One real request per candidate. Phase 1 experiment, not a recipe product API."""
import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.config import Settings, ConfigError
from app.services.iai import IAIService, ServiceError, SYSTEM
from scripts.probe_iai import load_model_listing, require_available_model

CANDIDATES = ("Furen-max", "Furen-large", "Furen-std")
AVAILABLE = {"Gin": 60.0, "Tonic Water": 180.0, "Lime Juice": 15.0}
USER_PROMPT = '''這是酒譜生成能力測試，請產生一杯「創意特調」，不要宣稱為經典酒譜。
現有材料只有 Gin 60 ml、Tonic Water 180 ml、Lime Juice 15 ml，另有足量冰塊。
風味需求：清爽、微酸、不要額外加糖。Gin 與 Tonic Water 都必須使用，Lime Juice 可選。
不可加入其他材料、裝飾物或額外加糖，不得超過上述庫存。步驟中的材料也必須遵守此限制。
只輸出一個 JSON 物件，不要 Markdown code fence 或其他說明，中文值使用台灣繁體中文。
物件必須且只能包含：
name：非空字串；recipe_type：固定字串「創意特調」；flavor：非空風味描述字串；
ingredients：材料物件陣列，每個物件必須且只能含 name（使用上方材料英文名稱）、amount（大於 0 的數字）、unit（固定字串「ml」）；
steps：非空的製作步驟字串陣列；glass：非空的建議杯型字串；ice：非空的冰塊描述字串。'''
EXPERIMENT_VERSION = "phase1-furen-recipe-v1"


class ProbeIngredient(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    name: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0, le=1000)
    unit: Literal["ml"]


class RecipeExperiment(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    recipe_type: Literal["創意特調"]
    flavor: str = Field(min_length=1, max_length=1000)
    ingredients: list[ProbeIngredient] = Field(min_length=1, max_length=8)
    steps: list[str] = Field(min_length=1, max_length=10)
    glass: str = Field(min_length=1, max_length=100)
    ice: str = Field(min_length=1, max_length=100)


def assess(text):
    result = {"json_valid": False, "pydantic_valid": False,
              "has_code_fence": "```" in text, "extra_text": "not_determined",
              "material_check": {"passed": False, "scope": "structured_ingredients_only"},
              "chinese_quality": "pending_human_review",
              "recipe_reasonableness": "pending_human_review",
              "recipe_completeness": {"schema_complete": False, "practical_completeness": "pending_human_review"}}
    try:
        data = json.loads(text)
        result["json_valid"] = True
        result["extra_text"] = "none_outside_json"
    except (ValueError, RecursionError):
        result["extra_text"] = "invalid_json_or_extra_text"
        return result
    try:
        recipe = RecipeExperiment.model_validate(data)
        if any(not step.strip() or len(step) > 1000 for step in recipe.steps):
            raise ValueError
    except ValidationError as error:
        # Only field paths/types; no validation inputs, context or raw errors.
        result["schema_errors"] = [{"field": list(e["loc"]), "type": e["type"]} for e in error.errors(include_input=False, include_context=False, include_url=False)]
        return result
    except ValueError:
        result["schema_errors"] = [{"field": ["steps"], "type": "blank_or_too_long"}]
        return result
    result["pydantic_valid"] = True
    result["validated_json"] = recipe.model_dump()
    result["recipe_completeness"]["schema_complete"] = True
    totals = {}
    for item in recipe.ingredients:
        totals[item.name] = totals.get(item.name, 0) + item.amount
    unknown = sorted(set(totals) - set(AVAILABLE))
    excess = sorted(name for name, amount in totals.items() if name in AVAILABLE and amount > AVAILABLE[name])
    missing = sorted({"Gin", "Tonic Water"} - set(totals))
    result["material_check"].update(passed=not (unknown or excess or missing), unknown=unknown,
                                    exceeds_available=excess, missing_required=missing, totals_ml=totals,
                                    note="步驟中是否偷加材料、風味與比例合理性需人工閱讀原文。")
    values = recipe.name + recipe.flavor + ''.join(recipe.steps) + recipe.glass + recipe.ice
    result["han_character_count"] = sum('\u4e00' <= c <= '\u9fff' for c in values)
    return result


async def compare(config, save_result, service_factory=IAIService):
    results = []
    for model in CANDIDATES:
        started = time.perf_counter()
        record = {"model_id": model, "source": "real_iai_api", "method": "POST",
                  "endpoint": config.base_url + "/v1/chat/completions", "system_prompt": SYSTEM,
                  "user_prompt": USER_PROMPT, "generation_parameters": {},
                  "parameter_note": "未送 temperature、seed、max_tokens 或 response_format；三者請求欄位相同，伺服器內部預設未知。"}
        try:
            response = await service_factory(config.model_copy(update={"model": model})).chat(USER_PROMPT, capture_incomplete=True)
            record.update(response)
            record["assessment"] = assess(response["text"])
            record["status"] = "passed" if (response.get("complete", False) and record["assessment"]["pydantic_valid"] and record["assessment"]["material_check"]["passed"]) else "validation_failed"
        except (ConfigError, ServiceError) as error:
            record.update(status="error", http_status=error.upstream_status,
                          elapsed_seconds=round(time.perf_counter() - started, 3),
                          error={"code": error.code, "message": str(error)})
        except Exception:
            record.update(status="error", http_status=None,
                          elapsed_seconds=round(time.perf_counter() - started, 3),
                          error={"code": "unexpected", "message": "比較工具未能完成，未輸出例外原文。"})
        results.append(record)
        save_result(record)  # Persist each request before attempting the next one.
        if record["status"] == "error":
            break  # Stop the experiment on API/network/config errors, no retries.
    return {"experiment_version": EXPERIMENT_VERSION, "source": "real_iai_api",
            "all_three_completed": len(results) == 3 and all(r["status"] != "error" for r in results),
            "single_sample_per_model": True, "statistical_representativeness": False,
            "recommendation": "pending_human_review", "results": results}


def main():
    parser = argparse.ArgumentParser(description="三個候選模型各一次相同酒譜 JSON 測試，不重查模型或重試。")
    parser.parse_args()
    try:
        config = Settings.load()
        config.require_key()
        listing = load_model_listing()
        for model in CANDIDATES:
            require_available_model(model, listing)
    except ConfigError as error:
        print(json.dumps({"status": "not_started", "error": {"code": error.code, "message": str(error)}}, ensure_ascii=False))
        return 1
    started = datetime.now(timezone.utc)
    folder = ROOT / "outputs" / "phase1" / (started.strftime("%Y%m%dT%H%M%S%fZ") + "_model_comparison")
    folder.mkdir(parents=True, exist_ok=False)
    def save(record):
        (folder / (record["model_id"] + ".json")).write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding="utf-8")
        if "text" in record:
            (folder / (record["model_id"] + "_raw_text.txt")).write_text(record["text"], encoding="utf-8")
    report = asyncio.run(compare(config, save))
    report.update(recorded_at=started.isoformat(), prompt_sha256=hashlib.sha256((SYSTEM + '\n' + USER_PROMPT).encode()).hexdigest(),
                  model_listing_evidence={"source": listing.get("source"), "recorded_at": listing.get("recorded_at"),
                                          "method": listing.get("method"), "http_status": listing.get("http_status")})
    (folder / "comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding="utf-8")
    rows = ["# iAI 模型比較（每個模型僅一次）", "", "| Model ID | HTTP | 秒 | JSON | Schema | 結構化材料限制 | 人工品質 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in report["results"]:
        a = r.get("assessment", {})
        rows.append(f'| {r["model_id"]} | {r.get("http_status")} | {r.get("elapsed_seconds")} | {a.get("json_valid")} | {a.get("pydantic_valid")} | {a.get("material_check", {}).get("passed")} | 待人工評估 |')
    rows.extend(["", "酒譜合理性、步驟完整性與繁體中文自然程度請閱讀各模型 raw_text.txt 與 comparison.json 後評估。", "原文僅經共同服務的敏感資訊遮蔽，未去除 code fence 或補寫內容。", "沒有統計代表性；未自動設定 LLM_MODEL，未宣稱原生 JSON Mode／Structured Outputs。"])
    (folder / "comparison.md").write_text('\n'.join(rows) + '\n', encoding="utf-8")
    print('\n'.join(rows))
    print("結果資料夾：" + str(folder))
    return 0 if report["all_three_completed"] and all(r["status"] == "passed" for r in report["results"]) else 1


if __name__ == "__main__":
    sys.exit(main())
