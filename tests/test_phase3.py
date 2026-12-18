"""Offline HTTP fixtures only. Never contact iAI or ComfyUI."""
import asyncio
import struct
import zlib
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.images import Images, describe, workflow
from app.services.recommend import CLASSICS, Preferences, render
from app.services.iai import IAIService


def drink(code="negroni"):
    c = CLASSICS[code]
    names = [p.name for p in c.parts]
    return render(c, set(names), Preferences(ingredients=names, allow_extra=True))


def test_catalog_visuals():
    for code in CLASSICS:
        pos, neg = describe(drink(code))
        assert pos.isascii() and neg.isascii()
    assert "ice cubes" in describe(drink())[0]
    assert "orange" in describe(drink())[0]
    assert "ice cubes" in describe(drink("white-lady"))[1]
    assert "garnish" in describe(drink("white-lady"))[1]
    assert "flute" in describe(drink("mimosa"))[0]
    assert workflow(*describe(drink()), 5)["3"]["inputs"]["seed"] == 5


def test_untrusted_requests():
    with TestClient(create_app()) as c:
        assert c.post("/api/images", json={"prompt": "x"}).status_code == 422
        assert c.post("/api/images", json={"recipe_id": uuid4().hex}).status_code == 404
        assert c.get("/api/images/" + uuid4().hex).status_code == 404


def test_validated_selection(monkeypatch):
    async def choose(self, prompt):
        assert "image_prompt" in prompt
        return {"text": '{"classic_ids":["negroni"],"image_prompt":"warm window light, natural wood bar","creative":null}'}

    monkeypatch.setattr(IAIService, "chat", choose)
    app = create_app()
    with TestClient(app) as client:
        selected = client.post("/api/recommend", json={"ingredients": drink().available}).json()[0]
        assert not app.state.images.jobs
        recipe = app.state.images.recipes[selected["recipe_id"]]
        assert "warm window light" in describe(recipe)[0]
        assert client.post("/api/images", json={"recipe_id": selected["recipe_id"], "seed": 1}).status_code == 422


def fixture_png():
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 768, 1024, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(1024 * (1 + 768 * 3)))) + chunk(b"IEND", b""))


@pytest.mark.parametrize("mode", ["ok", "timeout", "bad_png", "failed", "rejected", "offline"])
def test_jobs(tmp_path, mode):
    pid = str(uuid4())
    submits = []

    async def respond(req):
        if mode == "offline":
            raise httpx.ConnectError("offline")
        if req.url.path == "/prompt":
            submits.append(req)
            return httpx.Response(400 if mode == "rejected" else 200, json={"prompt_id": pid})
        if req.url.path == "/history/" + pid:
            if mode == "timeout":
                await asyncio.sleep(1)
            entry = {"status": {"status_str": "error" if mode == "failed" else "success",
                                "completed": True},
                     "outputs": {"9": {"images": [{"filename": "out.png", "type": "output",
                                                    "subfolder": ""}]}}}
            return httpx.Response(200, json={pid: entry})
        assert req.url.path == "/view"
        return httpx.Response(200, content=fixture_png() if mode == "ok" else b"bad")

    async def exercise():
        jobs = Images(tmp_path, httpx.MockTransport(respond), timeout=.1 if mode == "timeout" else 3)
        rid = jobs.register(drink())["recipe_id"]
        job = jobs.start(rid)
        assert jobs.start(rid) == job
        await jobs.task
        assert job["status"] == ("success" if mode == "ok" else "error")
        assert len(submits) <= 1
        assert jobs.recipes[rid].name == drink().name
        folder = tmp_path / job["job_id"]
        assert (folder / "workflow.json").exists()
        assert (folder / "original.png").exists() == (mode == "ok")
        if mode == "ok":
            assert (folder / "original.png").read_bytes() == fixture_png()
        if mode == "timeout":
            assert job["error"] == "timeout"

    asyncio.run(exercise())
