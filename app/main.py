"""Local-only Bartender AI. No public model request relay."""
import logging
from contextlib import asynccontextmanager
from ipaddress import ip_address

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.recommend import Preferences, Result, recommend
from app.config import Settings, ConfigError
from app.schemas.llm import HealthResponse, ModelsResponse
from app.services.iai import IAIService, ServiceError


def create_app(settings: Settings | None = None):
    @asynccontextmanager
    async def lifespan(app):
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
        yield

    app = FastAPI(title="Bartender AI", version="0.1.0", lifespan=lifespan)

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

    @app.post("/api/recommend", response_model=list[Result])
    async def recommendations(request: Request, pref: Preferences):
        if not local(request):
            return JSONResponse(status_code=403, content={"error": "local_only"})
        return await recommend(pref, settings if settings is not None else Settings.load())

    @app.get("/api/models", response_model=ModelsResponse)
    async def models(request: Request):
        if not local(request):
            return JSONResponse(status_code=403, content={"error": {"code": "local_only", "message": "此功能僅供本機驗證使用。"}})
        config = settings if settings is not None else Settings.load()
        return await IAIService(config).models()

    return app


app = create_app()
