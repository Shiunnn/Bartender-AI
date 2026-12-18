"""Single-process, loopback-only image queue. No automatic resubmission."""
import asyncio
import base64
import hashlib
import json
import secrets
import struct
from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.config import ROOT, Settings, ConfigError
from app.services.recommend import Result


class RegisteredRecipe(Result):
    recipe_id: str = Field(pattern="^[a-f0-9]{32}$")


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recipe_id: str = Field(pattern="^[a-f0-9]{32}$")
    regenerate: bool = Field(default=False, strict=True)
    model: Literal["Pic-small", "Pic-large"] = "Pic-small"


GLASS = {"古典杯": "short rocks glass", "高球杯": "tall cylindrical highball glass",
         "馬丁尼杯": "V-shaped martini glass", "雞尾酒杯": "stemmed coupe glass",
         "大雞尾酒杯": "large stemmed cocktail glass", "笛形杯": "champagne flute"}
COLOR = dict(紅褐="deep reddish brown", 透明="clear colorless", 琥珀="amber", 霧白="cloudy white",
             淡黃="pale yellow", 粉紅="pink", 深棕="dark brown", 金棕="golden brown",
             淡金="pale gold", 淡綠="pale green", 橙紅="orange red", 橘黃="yellow orange",
             淺棕="light brown", 桃紅="hot pink", 玫紅="rose red", 橙黃="golden orange",
             粉橙="peach pink", 淡紅="light red", 紅="red", 橙="orange", 橘="orange",
             黃="yellow", 綠="green", 藍="blue", 紫="purple", 白="white", 金="gold",
             棕="brown", 粉="pink", 黑="black", 深紅="deep red", 淺粉="pale pink",
             淡粉="pale pink", 玫瑰紅="rose red", 淺黃="light yellow", 金黃="golden yellow")
GARNISH = {"柳橙角": "orange wedge", "萊姆片": "lime wheel", "萊姆角": "lime wedge",
           "無": "plain clean rim", "半片柳橙": "half an orange slice on the rim",
           "檸檬皮油或綠橄欖": "one green olive", "半圈鹽口": "salt on half the rim",
           "檸檬皮捲": "lemon twist", "檸檬皮": "lemon peel", "薄荷葉": "mint leaf",
           "肉豆蔻粉": "nutmeg dusting", "檸檬皮油": "subtle lemon oil sheen",
           "柳橙皮與櫻桃": "orange peel and one cherry", "柳橙皮捲": "orange twist"}


def describe(recipe: Result):
    template, negative = (ROOT / "prompts/image_v1.txt").read_text(encoding="utf-8").splitlines()
    cubes = recipe.method == "直調" and recipe.ice == "方冰"
    if not cubes:
        negative += ", ice cubes, crushed ice"
    if recipe.garnish == "無":
        negative += ", garnish, fruit, herbs, straw"
    try:
        return template.format(glass=GLASS[recipe.glass], color=COLOR[recipe.visual.removesuffix("色")],
                               ice="large clear ice cubes" if cubes else "strained smooth surface",
                               style=recipe.image_prompt or "soft side lighting, dark bar background",
                               garnish=GARNISH[recipe.garnish]), negative
    except KeyError:
        raise HTTPException(422, "酒譜視覺欄位缺少可靠英文對應，未送出生成任務。") from None


def workflow(positive, negative, seed):
    graph = json.loads((ROOT / "archive/comfyui/sdxl_v1.json").read_text(encoding="utf-8"))
    graph["3"]["inputs"]["seed"] = seed
    graph["6"]["inputs"]["text"] = positive
    graph["7"]["inputs"]["text"] = negative
    return graph


def save_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


class GenerationError(Exception):
    pass


async def download(client, image):
    name = image["filename"]
    if (not isinstance(name, str) or not name.endswith(".png") or any(c in name for c in "/\\:")
            or image["type"] != "output" or image.get("subfolder")):
        raise GenerationError("invalid_output")
    data = bytearray()
    async with client.stream("GET", "/view", params={"filename": name, "type": "output"}) as response:
        response.raise_for_status()
        async for chunk in response.aiter_bytes():
            if len(data) + len(chunk) > 24 * 1024 * 1024:
                raise GenerationError("image_too_large")
            data.extend(chunk)
    if (not data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
            or data[16:24] != struct.pack(">II", 768, 1024)
            or not data.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82")):
        raise GenerationError("invalid_png")
    return data


async def school_image(client, settings, job, folder):
    key = settings.require_key()
    body = dict(model=job["model"], prompt=job["prompt"], n=1, size="1024x1024")
    save_json(folder / "request.json", body)
    job["status"] = "running"
    async with client.stream("POST", settings.base_url + "/v1/images/generations",
                             headers={"Authorization": "Bearer " + key, "Accept": "application/json"},
                             json=body) as response:
        response.raise_for_status()
        buf = bytearray()
        async for block in response.aiter_bytes():
            if len(buf) + len(block) > 32 * 1024 * 1024:
                raise GenerationError("image_too_large")
            buf.extend(block)
    job["status"] = "saving"
    if buf.startswith((b"\x89PNG", b"\xff\xd8", b"RIFF")):
        data = bytes(buf)
    else:
        payload = json.loads(buf)
        item = payload.get("data", payload.get("images", payload))
        if isinstance(item, list):
            item = item[0]
        if isinstance(item, dict):
            item = item.get("b64_json") or item.get("base64") or item.get("image") or item.get("url")
        if not isinstance(item, str) or item.startswith(("https:", "http:")):
            raise GenerationError("invalid_response")
        if item.startswith("data:image/"):
            item = item.split(",", 1)[1]
        data = base64.b64decode("".join(item.split()), validate=True)
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB\x60\x82"):
        job["format"] = "png"
    elif data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"):
        job["format"] = "jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        job["format"] = "webp"
    else:
        raise GenerationError("invalid_response")
    return data


class Images:
    def __init__(self, root=ROOT / "outputs/phase3", transport=None, timeout=300, *, settings=None, school=False):
        self.settings, self.school = settings, school
        self.root, self.transport, self.timeout = root, transport, timeout
        self.recipes, self.jobs = {}, {}
        self.task = None

    def register(self, recipe: Result):
        rid = uuid4().hex
        if len(self.recipes) >= 128:
            self.recipes.pop(next(iter(self.recipes)))
        self.recipes[rid] = recipe
        return dict(recipe.model_dump(), recipe_id=rid)

    def get(self, jid):
        if jid not in self.jobs and len(jid) == 32 and all(c in "0123456789abcdef" for c in jid):
            try:
                job = json.loads((self.root / jid / "job.json").read_text(encoding="utf-8"))
                if job.get("job_id") == jid and job.get("status") == "success" and job.get("format", "png") in ("png", "jpeg", "jpg", "webp"):
                    return job
            except (OSError, ValueError, AttributeError):
                pass
        if jid not in self.jobs:
            raise HTTPException(404, "找不到圖片任務。")
        return self.jobs[jid]

    def start(self, rid, model="Pic-small", regenerate=False):
        if rid not in self.recipes:
            raise HTTPException(404, "酒譜已失效，請重新選擇。")
        for previous in reversed(self.jobs.values()):
            if (not (regenerate and previous["status"] == "success") and previous["recipe_id"] == rid and previous["status"] != "error"
                    and (not self.school or previous["model"] == model)):
                return previous
        if self.task and not self.task.done():
            raise HTTPException(409, "已有圖片生成中。")
        recipe = self.recipes[rid]
        positive, negative = describe(recipe)
        jid = uuid4().hex
        seed = None if self.school else secrets.randbits(48)
        if self.school:
            positive += ". Single drink only, no lettering or watermark."
            if recipe.garnish == "無":
                positive += " No garnish."
            if recipe.id == "tequila-sunrise":
                positive += " Red syrup at the bottom fading to orange at the top."
            if recipe.method != "直調" or recipe.ice == "不加冰":
                positive += " No visible ice."
            negative = None
        job = dict(job_id=jid, recipe_id=rid, status="submitting", seed=seed,
                   prompt=positive, negative=negative, label="AI 生成成品示意圖",
                   created=datetime.now(timezone.utc).isoformat(), error=None,
                   model=model if self.school else "SDXL")
        if len(self.jobs) >= 128:
            self.jobs.pop(next(iter(self.jobs)))
        self.jobs[jid] = job
        self.task = asyncio.create_task(self.run(job, recipe))
        return job

    async def run(self, job, recipe):
        folder = self.root / job["job_id"]
        try:
            folder.mkdir(parents=True, exist_ok=False)
            if not self.school:
                graph = workflow(job["prompt"], job["negative"], job["seed"])
                graph["9"]["inputs"]["filename_prefix"] = "BartenderAI_" + job["job_id"]
                save_json(folder / "workflow.json", graph)
            save_json(folder / "recipe.json", recipe.model_dump(exclude={"reason"}))
            save_json(folder / "job.json", job)
            async with asyncio.timeout(self.timeout):
                async with httpx.AsyncClient(base_url="http://127.0.0.1:8188", trust_env=False,
                                             transport=self.transport, timeout=self.timeout if self.school else 20) as client:
                    if self.school:
                        data = await school_image(client, self.settings or Settings.load(), job, folder)
                    else:
                        data = await self.generate(client, graph, job, folder)
            temporary = folder / "original.part"
            temporary.write_bytes(data)
            temporary.replace(folder / ("original." + job.get("format", "png")))
            job.update(status="success", sha256=hashlib.sha256(data).hexdigest(),
                       url=f"/api/images/{job['job_id']}/file")
        except ConfigError as exc:
            job.update(status="error", error=exc.code)
        except (TimeoutError, httpx.TimeoutException):
            job.update(status="error", error="timeout")
        except httpx.HTTPStatusError as exc:
            job.update(status="error", error=f"http_{exc.response.status_code}")
        except httpx.HTTPError:
            job.update(status="error", error="iai_unavailable" if self.school else "comfy_unavailable")
        except GenerationError as exc:
            job.update(status="error", error=str(exc))
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            job.update(status="error", error="invalid_response")
        except OSError:
            job.update(status="error", error="storage")
        except asyncio.CancelledError:
            job.update(status="error", error="shutdown")
            raise
        finally:
            job["finished"] = datetime.now(timezone.utc).isoformat()
            try:
                save_json(folder / "job.json", job)
            except OSError:
                job.update(status="error", error="storage")

    async def generate(self, client, graph, job, folder):
        response = await client.post("/prompt", json={"prompt": graph})
        response.raise_for_status()
        pid = str(UUID(response.json()["prompt_id"]))
        job.update(status="queued", prompt_id=pid)
        save_json(folder / "job.json", job)
        while True:
            response = await client.get("/history/" + pid)
            response.raise_for_status()
            entry = response.json().get(pid)
            if entry:
                status = entry["status"]
                if status.get("status_str") == "error":
                    raise GenerationError("execution_failed")
                if status.get("completed") and status.get("status_str") == "success":
                    job["status"] = "saving"
                    return await download(client, entry["outputs"]["9"]["images"][0])
            if job["status"] == "queued":
                queue = await client.get("/queue")
                queue.raise_for_status()
                if any(row[1] == pid for row in queue.json()["queue_running"]):
                    job["status"] = "running"
            await asyncio.sleep(2)
