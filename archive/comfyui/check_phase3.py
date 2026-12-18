"""One local, real ComfyUI submission via the FastAPI routes. No iAI or mocks."""
import hashlib
import json
import sys
import time
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import ROOT
from app.main import create_app
from app.services.recommend import CLASSICS, Preferences, render
from app.services.images import save_json


def main():
    with httpx.Client(base_url="http://127.0.0.1:8188", trust_env=False, timeout=10) as comfy:
        stats = comfy.get("/system_stats").raise_for_status().json()
        gpu = next((d for d in stats["devices"] if d["type"] == "cuda" and "4060" in d["name"]), None)
        if not gpu:
            sys.exit("RTX 4060 CUDA unavailable")
        models = comfy.get("/object_info/CheckpointLoaderSimple").raise_for_status().json()
        if "sd_xl_base_1.0.safetensors" not in models["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]:
            sys.exit("SDXL Base missing")
        queue = comfy.get("/queue").raise_for_status().json()
        if queue["queue_running"] or queue["queue_pending"]:
            sys.exit("ComfyUI busy")
    app = create_app(local_images=True)
    c = CLASSICS["negroni"]
    names = [p.name for p in c.parts]
    recipe = render(c, set(names), Preferences(ingredients=names, allow_extra=True))
    rid = app.state.images.register(recipe)["recipe_id"]
    with TestClient(app) as api:
        job = api.post("/api/images", json={"recipe_id": rid}).raise_for_status().json()
        jid = job["job_id"]
        last = None
        while True:
            job = api.get("/api/images/" + jid).raise_for_status().json()
            if job["status"] != last:
                print(jid, job["status"], flush=True)
                last = job["status"]
            if last == "error":
                sys.exit(job["error"])
            if last == "success":
                break
            time.sleep(2)
        raw = api.get(job["url"]).raise_for_status().content
        folder = app.state.images.root / jid
        if (hashlib.sha256(raw).hexdigest() != job["sha256"]
                or raw != (folder / "original.png").read_bytes()):
            sys.exit("SHA256 mismatch")
        system = stats["system"]
        save_json(folder / "environment.json", {
            "gpu": gpu["name"], "vram": gpu["vram_total"],
            "versions": {key: system.get(key) for key in ("comfyui_version", "pytorch_version", "python_version")},
            "model_sha256": "31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b",
            "model_hash_source": "expected upstream hash; setup_comfy.ps1 verifies before launch"
        })
        print("PHASE 3 REAL PASS", jid, job["sha256"])


if __name__ == "__main__":
    try:
        main()
    except httpx.HTTPError as exc:
        sys.exit(type(exc).__name__ + ": check localhost:8188 and ComfyUI logs")
