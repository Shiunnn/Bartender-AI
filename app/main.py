"""Local-only Bartender AI. No public model request relay."""
import asyncio
import json
from datetime import datetime, timezone
import logging
from uuid import uuid4
from contextlib import asynccontextmanager
from ipaddress import ip_address

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from app.services.images import Images, Selection, RegisteredRecipe, save_json

from app.services.recommend import local_matches, Result, CLASSICS, Preferences, recommend, read, render
from app.config import ROOT, Settings, ConfigError
from app.schemas.llm import HealthResponse, ModelsResponse
from app.services.iai import IAIService, ServiceError


def create_app(settings: Settings | None = None, *, local_images=False):
    images = Images(settings=settings, school=not local_images)

    @asynccontextmanager
    async def lifespan(app):
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
        try:
            yield
        finally:
            if images.task and not images.task.done():
                images.task.cancel()
                await asyncio.gather(images.task, return_exceptions=True)

    app = FastAPI(title="Bartender AI", version="0.3.0", lifespan=lifespan)
    app.state.images = images

    async def safe_error(request: Request, error):
        return JSONResponse(status_code=error.public_status,
                            content={"error": {"code": error.code, "message": str(error)}})

    app.add_exception_handler(ConfigError, safe_error)
    app.add_exception_handler(ServiceError, safe_error)

    @app.get("/health", response_model=HealthResponse)
    async def health():
        return HealthResponse()

    def local(request: Request):

        host = request.client.host if request.client else ""
        try:
            local = ip_address(host).is_loopback
        except ValueError:
            local = host == "testclient"  # Starlette's in-process test transport.
        return local

    @app.get("/api/capabilities")
    async def capabilities(request: Request):
        require_local(request)
        try:
            (settings or Settings.load()).require_key()
        except ConfigError as exc:
            return {"ai": False, "reason": exc.code}
        return {"ai": True}

    @app.post("/api/recommend/local", response_model=list[RegisteredRecipe])
    async def offline(request: Request, pref: Preferences):
        require_local(request)
        return save_results(request, pref, local_matches(pref), offline=True)

    @app.post("/api/recommend", response_model=list[RegisteredRecipe])
    async def recommendations(request: Request, pref: Preferences):
        if not local(request):
            return JSONResponse(status_code=403, content={"error": "local_only"})
        def archive(prompt, answer):
            if request.client and request.client.host == "testclient":
                return
            folder = ROOT / "outputs/recommendations"
            try:
                folder.mkdir(parents=True, exist_ok=True)
                save_json(folder / (uuid4().hex + ".json"), {"prompt": prompt, "response": answer})
            except OSError:
                logging.warning("Could not save local prompt evidence")

        results = await recommend(pref, settings if settings is not None else Settings.load(), archive)
        return save_results(request, pref, results)

    def save_results(request, pref, results, offline=False):
        if results and request.client and request.client.host != "testclient":
            try:
                folder = images.root.parent / "history"
                folder.mkdir(parents=True, exist_ok=True)
                save_json(folder / (uuid4().hex + ".json"), {
                    "created": datetime.now(timezone.utc).isoformat(),
                    "items": [item.model_dump() for item in results],
                    "pref": pref.model_dump(), "offline": offline})
            except OSError:
                logging.warning("Could not save recommendation history")
        return [images.register(item) for item in results]

    @app.delete("/api/history/{key}")
    async def remove_history(request: Request, key: str, photo: bool = False):
        require_local(request)
        if request.headers.get("x-bar-action") != "remove":
            raise HTTPException(403, "請從紀錄頁操作。")
        if key != "all" and (len(key) != 32 or any(c not in "0123456789abcdef" for c in key)):
            raise HTTPException(404, "無此紀錄。")
        root = images.root.parent
        moved = 0
        try:
            for is_photo, folder, pattern in [(False, root / "history", "*.json"), (True, images.root, "*/recipe.json")]:
                if key != "all" and photo != is_photo:
                    continue
                for path in list(folder.glob(pattern)):
                    src = path.parent if is_photo else path
                    code = src.stem
                    if key not in ("all", code) or len(code) != 32 or any(c not in "0123456789abcdef" for c in code):
                        continue
                    if src.is_symlink() or src.resolve().parent != folder.resolve():
                        continue
                    if is_photo:
                        try:
                            if images.get(code)["status"] != "success":
                                continue
                        except HTTPException:
                            continue
                    dest = root / "removed" / folder.name
                    dest.mkdir(parents=True, exist_ok=True)
                    target = dest / src.name
                    if target.exists():
                        raise HTTPException(409, "封存區有相同紀錄，請先檢查。")
                    src.rename(target)
                    if is_photo:
                        images.jobs.pop(code, None)
                    moved += 1
        except OSError:
            raise HTTPException(409, "部分紀錄無法移除，請關閉使用中的圖片。") from None
        if not moved and key != "all":
            raise HTTPException(404, "無此紀錄。")
        return {"removed": moved}

    @app.get("/api/history")
    async def history(request: Request):
        require_local(request)
        rows = []
        paths = list((images.root.parent / "history").glob("*.json"))
        paths.extend(images.root.glob("*/recipe.json"))
        for path in sorted(paths, key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if path.name == "recipe.json":
                    job = images.get(path.parent.name)
                    if job["status"] != "success" or not (path.parent / ("original." + job.get("format", "png"))).is_file():
                        continue
                    recipe = Result.model_validate({**raw, "reason": ""})
                    rows.append(dict(created=job["created"], items=[recipe.name], key=job["job_id"], photo=True))
                else:
                    rows.append(dict(created=raw["created"], items=[i["name"] for i in raw["items"]],
                                     key=path.stem, photo=False))
            except (HTTPException, KeyError, OSError, ValueError, TypeError):
                continue
            if len(rows) >= 80:
                break
        return rows

    @app.get("/api/history/{key}")
    async def reopen(request: Request, key: str, photo: bool = False):
        require_local(request)
        if len(key) != 32 or any(c not in "0123456789abcdef" for c in key):
            raise HTTPException(404, "無此紀錄。")
        try:
            if photo:
                job = images.get(key)
                raw = json.loads((images.root / key / "recipe.json").read_text(encoding="utf-8"))
                item = Result.model_validate({**raw, "reason": ""})
                versions = [job]
                for path in images.root.glob("*/recipe.json"):
                    if path.parent.name == key:
                        continue
                    try:
                        other = json.loads(path.read_text(encoding="utf-8"))
                        if all(raw.get(k) == other.get(k) for k in ("name", "parts", "visual", "glass", "ice", "garnish", "method", "image_prompt")):
                            version = images.get(path.parent.name)
                            if version["status"] == "success":
                                versions.append(version)
                    except (HTTPException, ValueError, OSError, AttributeError):
                        continue
                return [dict(images.register(item), versions=versions, compare=False)]
            path = images.root.parent / "history" / (key + ".json")
            raw = json.loads(path.read_text(encoding="utf-8"))
            pref = Preferences.model_validate(raw["pref"])
            return [dict(images.register(Result.model_validate(i)), pref=pref.model_dump(), offline=raw.get("offline", False)) for i in raw["items"]]
        except (OSError, ValueError, KeyError, TypeError):
            raise HTTPException(404, "無法讀取這筆紀錄。") from None

    @app.get("/api/classics")
    async def classics():
        return [dict(id=c.id, name=c.name, english=c.english, flavor=c.flavor,
                     ingredients=[part.name for part in c.parts]) for c in CLASSICS.values()]

    @app.post("/api/classics/{code}")
    async def select_classic(code: str, request: Request, pref: Preferences):
        require_local(request)
        if code not in CLASSICS:
            raise HTTPException(404, "查無酒譜。")
        from app.services.recommend import normalize
        recipe = CLASSICS[code]
        names = {part.name for part in recipe.parts}
        result = render(recipe, names, Preferences(ingredients=list(names), allow_extra=True))
        owned = {normalize(s) for s in pref.ingredients}
        result.available = [p.name for p in recipe.parts if p.name in owned]
        result.missing = [p.name for p in recipe.parts if p.name not in owned]
        result.ready = not result.missing
        result.match = round(100 * len(result.available) / len(names), 1)
        result.reason = f"依 {recipe.source.publisher} 配方整理。"
        return images.register(result)

    def require_local(request):
        if not local(request):
            raise HTTPException(403, "僅限本機使用。")

    @app.post("/api/images", status_code=202)
    async def submit(request: Request, selection: Selection):
        require_local(request)
        return images.start(selection.recipe_id, selection.model, selection.regenerate)

    @app.get("/api/images/{job_id}")
    async def progress(request: Request, job_id: str):
        require_local(request)
        return images.get(job_id)

    @app.get("/api/images/{job_id}/file")
    async def original(request: Request, job_id: str):
        require_local(request)
        job = images.get(job_id)
        path = images.root / job_id / ("original." + job.get("format", "png"))
        if job["status"] != "success" or not path.is_file():
            raise HTTPException(409, "尚無可讀取的原圖。")
        return FileResponse(path, media_type="image/" + job.get("format", "png"))

    @app.get("/api/models", response_model=ModelsResponse)
    async def models(request: Request):
        if not local(request):
            return JSONResponse(status_code=403, content={"error": {"code": "local_only", "message": "此功能僅供本機驗證使用。"}})
        config = settings if settings is not None else Settings.load()
        return await IAIService(config).models()

    @app.get("/api/ingredients")
    async def ingredients():
        return read("ingredients.json")

    app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="web")
    return app


app = create_app()
