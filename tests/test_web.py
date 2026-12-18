"""Offline checks. No iAI calls."""
import asyncio
import base64
import json

import httpx
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.services.images import Images
from test_phase3 import drink, fixture_png


def test_bar_and_classics():
    with TestClient(create_app()) as client:
        assert "調酒台" in client.get("/").text
        assert client.get("/js/bar.js").status_code == 200
        assert client.get("/.env").status_code == 404
        assert len(client.get("/api/classics").json()) == 32
        item = client.post("/api/classics/negroni", json={"ingredients": ["gin"]}).json()
        assert item["match"] == 33.3 and len(item["missing"]) == 2
        assert client.post("/api/images", json={"recipe_id": item["recipe_id"], "model": "other"}).status_code == 422


def test_school_image(tmp_path):
    calls = []

    def respond(request):
        calls.append(request.url.path)
        body = json.loads(request.content)
        assert body["model"] == "Pic-small" and body["n"] == 1
        return httpx.Response(200, json={"data": [{"b64_json": base64.b64encode(fixture_png()).decode()}]})

    async def exercise():
        images = Images(tmp_path, httpx.MockTransport(respond), school=True, settings=Settings(api_key="offline"))
        rid = images.register(drink())["recipe_id"]
        job = images.start(rid)
        await images.task
        assert job["status"] == "success"
        assert images.start(rid) == job
        assert calls == ["/aihub/v1/images/generations"]
        new = images.start(rid, regenerate=True)
        assert new["job_id"] != job["job_id"]
        await images.task
        assert len(calls) == 2
        assert Images(tmp_path).get(job["job_id"])["status"] == "success"
        app = create_app()
        app.state.images.root = tmp_path
        with TestClient(app) as client:
            rows = client.get("/api/history").json()
            assert len([row for row in rows if row["photo"]]) == 2
            restored = client.get("/api/history/" + job["job_id"] + "?photo=true").json()[0]
            assert len(restored["versions"]) == 2
            assert client.get(job["url"]).content == fixture_png()
        assert (tmp_path / job["job_id"] / "original.png").read_bytes() == fixture_png()

    asyncio.run(exercise())


def test_without_key(tmp_path):
    app = create_app(Settings())
    app.state.images.root = tmp_path / "phase3"
    with TestClient(app) as client:
        assert client.get("/api/capabilities").json() == {"ai": False, "reason": "missing_key"}
        payload = {"ingredients": ["gin", "campari", "sweet vermouth", "dry vermouth", "lemon juice", "triple sec"]}
        rows = client.post("/api/recommend/local", json=payload).json()
        assert len(rows) == 3 and all(row["ready"] and row["source"] for row in rows)
        assert client.post("/api/recommend/local", json={"ingredients": ["gin"]}).json() == []
        result = client.post("/api/recommend/local", json={"ingredients": ["gin", "apple juice"],
                             "allow_extra": True, "max_extra": 1, "non_alcoholic": True}).json()
        assert [r["id"] for r in result] == ["apfelschorle"]
        assert not app.state.images.jobs


def test_history_removal(tmp_path):
    app = create_app(Settings())
    app.state.images.root = tmp_path / "phase3"
    folder = tmp_path / "history"
    folder.mkdir()
    for code in ["a"*32, "b"*32]:
        (folder / (code + ".json")).write_text('{"created":"2026","items":[]}')
    headers = {"X-Bar-Action": "remove"}
    with TestClient(app) as client:
        assert client.delete("/api/history/all").status_code == 403
        assert client.delete("/api/history/bad", headers=headers).status_code == 404
        assert client.delete("/api/history/" + "a"*32, headers=headers).json() == {"removed": 1}
        assert len(client.get("/api/history").json()) == 1
        assert client.delete("/api/history/all", headers=headers).json() == {"removed": 1}
        assert client.get("/api/history").json() == []
        assert len(list((tmp_path / "removed/history").glob("*.json"))) == 2
