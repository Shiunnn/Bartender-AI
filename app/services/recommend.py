"""Phase 2. Only local recipes supply classic quantities and instructions."""
import json
import logging
import unicodedata
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError, model_validator

from app.config import ROOT
from app.services.iai import IAIService, ServiceError

Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=48)]
Strength = Literal["none", "light", "medium", "strong"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Preferences(Strict):
    ingredients: list[Label] = Field(min_length=1, max_length=40)
    flavor: Label = "不限"
    occasion: Label = "不限"
    strength: Literal["any", "none", "light", "medium", "strong"] = "any"
    non_alcoholic: bool = False
    allow_extra: bool = False

    @model_validator(mode="after")
    def consistent(self):
        if self.non_alcoholic and self.strength not in ("any", "none"):
            raise ValueError("無酒精與指定酒精偏好衝突")
        return self


class Part(Strict):
    name: Label
    ml: float = Field(gt=0, le=300, allow_inf_nan=False)


class Blend(Strict):
    name: Label = Field(pattern=r"^[一-鿿A-Za-z0-9 ・]+$")
    english: Label = Field(pattern=r"^[A-Za-z][A-Za-z0-9 '-]*$")
    flavor: Label = Field(pattern=r"^[一-鿿、， ]+$")
    visual: Label = Field(pattern=r"^[一-鿿、， ]+$")
    parts: list[Part] = Field(min_length=2, max_length=6)


class Source(Strict):
    publisher: Label
    url: str = Field(pattern=r"^https://iba-world\.com/iba-cocktail/[a-z-]+/$")
    accessed: Label
    original: str = Field(min_length=1, max_length=400)


class Classic(Blend):
    id: Label
    source: Source
    method: Literal["直調", "攪拌", "搖盪", "注入", "輕攪"]
    glass: Label
    garnish: Label


class Plan(Strict):
    classic_ids: list[Label] = Field(max_length=3)
    creative: Blend | None


class Result(Blend):
    kind: Literal["經典酒譜", "AI 創意特調"]
    id: Label | None
    source: Source | None
    available: list[Label]
    missing: list[Label]
    match: float = Field(ge=0, le=100)
    ready: bool
    strength: Strength
    reason: str
    method: Label
    glass: Label
    ice: Label
    garnish: Label
    steps: list[Label]


def key(s):
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def read(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


ALIASES, ALCOHOL = {}, {}
for row in read("ingredients.json"):
    canonical = row["aliases"][0]
    if type(row["alcohol"]) is not bool or canonical in ALCOHOL:
        raise ValueError("材料資料錯誤")
    ALCOHOL[canonical] = row["alcohol"]
    for alias in row["aliases"]:
        if ALIASES.setdefault(key(alias), canonical) != canonical:
            raise ValueError("別名衝突")


def normalize(s):
    return ALIASES.get(key(s))


def strength(parts):
    total = sum(p.ml for p in parts)
    base = sum(p.ml for p in parts if ALCOHOL[p.name])
    if not base:
        return "none"
    return "light" if base / total <= .25 else "medium" if base / total <= .6 else "strong"


def validate_parts(parts):
    total = sum(p.ml for p in parts)
    if not 45 <= total <= 350 or len({p.name for p in parts}) != len(parts):
        raise ValueError("volume_or_duplicate")
    for p in parts:
        if p.name not in ALCOHOL or p.ml < 1 or p.ml > total * .95:
            raise ValueError("amount_or_ratio")
        if p.name == "糖漿" and p.ml > min(30, total * .25):
            raise ValueError("syrup_limit")
    if sum(p.ml for p in parts if ALCOHOL[p.name]) > 120:
        raise ValueError("alcohol_volume")


CLASSICS = {}
for item in read("classics.json"):
    recipe = Classic.model_validate(item)
    validate_parts(recipe.parts)
    if recipe.id in CLASSICS or not recipe.source.url.endswith("/" + recipe.id + "/"):
        raise ValueError("經典酒譜識別碼錯誤")
    CLASSICS[recipe.id] = recipe

STEPS = {
    "攪拌": ["材料倒入加冰的攪拌杯拌勻。", "濾入預冷的杯子。"],
    "搖盪": ["將所有材料放入雪克杯，加冰搖勻。", "濾入預冷的杯子。"],
    "注入": ["先倒入柳橙汁。", "沿杯壁倒入氣泡酒，輕輕拌勻。"],
    "輕攪": ["將白桃泥放入加冰的攪拌杯。", "加入氣泡酒，輕攪後倒入預冷的杯子。"],
    "直調": ["杯中放入冰塊。", "依材料順序倒入，輕輕拌勻。"],
}


def render(recipe, owned, pref):
    classic = isinstance(recipe, Classic)
    names = [p.name for p in recipe.parts]
    have = [n for n in names if n in owned]
    lack = [n for n in names if n not in owned]
    level = strength(recipe.parts)
    if not have or (lack and not pref.allow_extra):
        raise ValueError("inventory")
    if pref.non_alcoholic and level != "none":
        raise ValueError("non_alcoholic")
    if pref.strength not in ("any", level):
        raise ValueError("strength")
    method = recipe.method if classic else "直調"
    glass = recipe.glass if classic else "高球杯"
    garnish = recipe.garnish if classic and pref.allow_extra else "無"
    return Result(**recipe.model_dump(include=set(Blend.model_fields)),
                  id=recipe.id if classic else None, source=recipe.source if classic else None,
                  kind="經典酒譜" if classic else "AI 創意特調",
                  available=have, missing=lack, ready=not lack, strength=level,
                  match=round(100 * len(have) / len(names), 1),
                  reason=f"以{pref.occasion}情境與{pref.flavor}偏好篩選，風味為{recipe.flavor}，已有 {len(have)}/{len(names)} 種材料。",
                  method=method, glass=glass, ice="不加冰" if method == "注入" else "方冰",
                  garnish=garnish, steps=STEPS[method])


def creative(blend, allowed):
    parts = []
    for p in blend.parts:
        name = normalize(p.name)
        if name not in allowed:
            raise ValueError("unknown_or_disallowed")
        parts.append(Part(name=name, ml=p.ml))
    validate_parts(parts)
    for c in CLASSICS.values():
        if key(blend.name) in (key(c.name), key(c.english)) or key(blend.english) == key(c.english):
            raise ValueError("classic_name")
        if {p.name for p in parts} == {p.name for p in c.parts}:
            raise ValueError("classic_parts")
    fizz = {"蘇打水", "通寧水", "普羅賽克氣泡酒"}
    return blend.model_copy(update={"parts": sorted(parts, key=lambda p: p.name in fizz)})


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate_key")
    return fields


def parse_plan(text):
    raw = text.strip()
    try:
        data = json.loads(raw, object_pairs_hook=unique_fields)
    except json.JSONDecodeError:
        # Only recover {body,body}} where the first copy omitted its closing braces.
        middle = len(raw) // 2
        if (len(raw) % 2 or not raw.startswith('{"classic_ids":')
                or not raw.endswith("}}") or raw[middle - 1:middle] != ","
                or raw[1:middle - 1] != raw[middle:-2]):
            raise
        data = json.loads("{" + raw[middle:], object_pairs_hook=unique_fields)
        logging.getLogger(__name__).warning("recipe_repair=identical_repeated_envelope")
    return Plan.model_validate(data)


async def recommend(pref, settings, record=None):
    zero = pref.non_alcoholic or pref.strength == "none"
    owned = {n for s in pref.ingredients if (n := normalize(s)) and not (zero and ALCOHOL[n])}
    if not owned:
        return []
    allowed = {n for n in ALCOHOL if (pref.allow_extra or n in owned) and not (zero and ALCOHOL[n])}
    candidates = {}
    for code, c in CLASSICS.items():
        try:
            candidates[code] = render(c, owned, pref)
        except ValueError:
            continue
    if not candidates and len(allowed) < 2:
        return []
    context = dict(pref.model_dump(exclude={"ingredients"}), owned=sorted(owned),
                   alcoholic=sorted(n for n in allowed if ALCOHOL[n]),
                   zero=sorted(n for n in allowed if not ALCOHOL[n]),
                   classics=[[k, d.flavor, d.strength, d.match, d.missing] for k, d in candidates.items()])
    prompt = (ROOT / "prompts/recommend_v2.txt").read_text(encoding="utf-8") + json.dumps(
        context, ensure_ascii=False, separators=(",", ":"))
    if len(prompt) > 4000:
        raise ServiceError("prompt_limit", "輸入過長，請縮短偏好。", 422)
    service = IAIService(settings.model_copy(update={"model": "Furen-std"}))
    answer = await service.chat(prompt)
    if record:
        record(prompt, answer)
    try:
        stage = "plan"
        plan = parse_plan(answer["text"])
        stage = "classic_ids"
        ids = plan.classic_ids
        if len(set(ids)) != len(ids) or len(ids) + bool(plan.creative) > 3:
            raise ValueError("count_or_duplicate")
        result = [candidates[i] for i in ids]
        if plan.creative:
            stage = "creative.parts"
            result.append(render(creative(plan.creative, allowed), owned, pref))
        return result
    except (ValueError, KeyError, RecursionError) as exc:
        if isinstance(exc, ValidationError):
            error = exc.errors(include_input=False, include_context=False)[0]
            fields = set(Plan.model_fields) | set(Blend.model_fields) | set(Part.model_fields)
            stage = ".".join(str(x) if isinstance(x, int) or x in fields else "unknown"
                             for x in error["loc"])
            detail = error["type"]
        elif isinstance(exc, json.JSONDecodeError):
            detail = f"JSON offset {exc.pos}"
        elif isinstance(exc, KeyError):
            detail = "unknown_id"
        else:
            detail = str(exc) if str(exc) in {"duplicate_key", "volume_or_duplicate", "amount_or_ratio", "syrup_limit", "alcohol_volume", "inventory", "non_alcoholic", "strength", "unknown_or_disallowed", "classic_name", "classic_parts", "count_or_duplicate"} else "constraint"
        raise ServiceError("invalid_recipe", f"配方驗證失敗（{stage}: {detail}）。") from None
