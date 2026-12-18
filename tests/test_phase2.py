"""Offline only. No real credentials or network."""
import json

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.services.iai import IAIService
from app.services.recommend import CLASSICS, normalize


def test_repeated_envelope(run):
    from app.services.recommend import parse_plan

    run.answer["creative"] = mix(("橙汁", 90), ("氣泡水", 90))
    raw = json.dumps(run.answer, separators=(",", ":"))
    repeated = raw[:-2] + "," + raw[1:]
    assert parse_plan(repeated) == parse_plan(raw)
    for broken in (raw[:-1], repeated.replace("90", "80", 1),
                   raw.replace('"classic_ids":[]', '"classic_ids":["bad"],"classic_ids":[]')):
        with pytest.raises(ValueError):
            parse_plan(broken)


def test_replay_saved_response(monkeypatch):
    import asyncio
    import hashlib
    from app.config import ROOT
    from app.services.recommend import Preferences, recommend

    path = ROOT / "outputs/phase2/20261216T083219597243Z/real.json"
    if not path.exists():
        pytest.skip("Private local evidence unavailable")
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "d5a0299620fe382b82d12fc4ef0538587eb54653c3668e73757dbcf760c66677"
    evidence = json.loads(raw)
    with pytest.raises(json.JSONDecodeError):
        json.loads(evidence["response"]["text"])
    context = json.loads(evidence["prompt"].splitlines()[-1])
    pref = Preferences(ingredients=context["owned"], **{
        k: context[k] for k in ("flavor", "occasion", "strength", "non_alcoholic", "allow_extra")
    })

    async def replay(self, prompt):
        return evidence["response"]

    monkeypatch.setattr(IAIService, "chat", replay)
    results = asyncio.run(recommend(pref, Settings()))
    assert [r.id for r in results] == ["white-lady", None]
    assert all(r.ready and r.match == 100 for r in results)
    assert sum(p.ml for p in results[1].parts) == 285


@pytest.fixture
def run(monkeypatch):
    calls = []

    async def mock_chat(self, prompt):
        calls.append(prompt)
        assert self.settings.model == "Furen-std"
        return {"text": json.dumps(run.answer)}

    monkeypatch.setattr(IAIService, "chat", mock_chat)
    client = TestClient(create_app(Settings()))

    def run(items, **kw):
        return client.post("/api/recommend", json={"ingredients": items, **kw})

    run.calls = calls
    run.answer = {"classic_ids": [], "creative": None}
    return run


def test_catalog():
    assert len(CLASSICS) == 32
    assert normalize("  ＧＩＮ ") == "琴酒"
    assert normalize("青檸汁") != normalize("檸檬汁")
    assert normalize("unknown") is None


def test_locked(run):
    run.answer["classic_ids"] = ["white-lady"]
    data = run(["gin", "琴酒", "Triple Sec", "lemon juice"]).json()[0]
    assert data["match"] == 100 and data["missing"] == []
    assert [p["ml"] for p in data["parts"]] == [40, 30, 20]
    assert data["source"]["url"].endswith("/white-lady/")
    run.answer["parts"] = []
    assert run(["gin", "Triple Sec", "檸檬汁"]).status_code == 502


def test_missing(run):
    run.answer["classic_ids"] = ["white-lady"]
    d = run(["gin", "Triple Sec"], allow_extra=True).json()[0]
    assert d["missing"] == ["檸檬汁"] and d["match"] == 66.7
    assert run(["gin", "Triple Sec"]).status_code == 502


def mix(*pairs):
    return {"name": "晨光", "english": "Sunrise Glow", "flavor": "果香",
            "visual": "橙黃", "parts": [{"name": n, "ml": v} for n, v in pairs]}


def test_zero(run):
    run.answer["creative"] = mix(("橙汁", 90), ("氣泡水", 90))
    d = run(["orange juice", "soda water"], non_alcoholic=True).json()[0]
    assert d["strength"] == "none" and d["kind"] == "AI 創意特調"
    run.answer["creative"] = mix(("琴酒", 30), ("氣泡水", 90))
    assert run(["琴酒", "橙汁", "氣泡水"], non_alcoholic=True, allow_extra=True).status_code == 502


@pytest.mark.parametrize("pair", [("未知", 30), ("Gin", 200), ("Gin", -1),
                                  ("Gin", 0), ("伏特加", 30), ("氣泡水", 30)])
def test_reject(run, pair):
    run.answer["creative"] = mix(pair, ("蘇打水", 100))
    assert run(["gin", "蘇打水"]).status_code == 502


def test_limits(run):
    assert run(["   "]).status_code == 422
    assert run(["未知"]).json() == []
    assert run(["gin"], non_alcoholic=True, strength="strong").status_code == 422
    assert not run.calls
    run.answer["classic_ids"] = ["a", "b", "c", "d"]
    assert run(["gin", "tonic"]).status_code == 502
    assert len(run.calls) == 1


def test_budget_and_reasons(run):
    run.answer.update(classic_ids=["negroni"], reasons=["草本苦甜，適合慢飲。"])
    assert run(["gin"], allow_extra=True, max_extra=1).status_code == 502
    assert run(["gin"], allow_extra=True, max_extra=2).json()[0]["reason"] == "草本苦甜，適合慢飲。"
    assert run(["gin"], allow_extra=True, max_extra=4).status_code == 422
    run.answer["reasons"] = []
    assert run(["gin"], allow_extra=True, max_extra=2).status_code == 502


def test_zero_catalog(run):
    run.answer["classic_ids"] = ["apfelschorle"]
    item = run(["apple juice", "soda water"], non_alcoholic=True).json()[0]
    assert item["strength"] == "none" and item["ice"] == "不加冰"
    assert item["source"]["publisher"] == "All Tastes German"
