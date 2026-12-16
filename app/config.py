"""Load project-local settings without printing credentials or validation inputs."""
import os
from pathlib import Path
from typing import Mapping

from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://www.iai.nkust.edu.tw/aihub"


class ConfigError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.public_status = 503
        self.upstream_status = None


class Settings(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)
    provider: str = "iai"
    base_url: str = BASE_URL
    api_key: SecretStr = Field(default=SecretStr(""), repr=False)
    model: str = Field(default="", max_length=128)
    timeout: float = Field(default=45, ge=1, le=120)

    @classmethod
    def load(cls, env_file: Path | None = ROOT / ".env", environ: Mapping[str, str] | None = None):
        process = os.environ if environ is None else environ
        try:
            file_values = dotenv_values(env_file, interpolate=False) if env_file else {}
            def value(*names, default=""):
                for source in (process, file_values):
                    for name in names:
                        if source.get(name) and str(source[name]).strip():
                            return str(source[name]).strip()
                return default
            config = cls(
                provider=value("LLM_PROVIDER", default="iai"),
                base_url=value("LLM_BASE_URL", "IAI_API_BASE_URL", default=BASE_URL).rstrip("/"),
                api_key=value("LLM_API_KEY", "IAI_API_KEY"),
                model=value("LLM_MODEL", "IAI_MODEL_ID"),
                timeout=value("LLM_TIMEOUT_SECONDS", default="45"),
            )
            config.validate_destination()
            return config
        except ConfigError:
            raise
        except (ValidationError, ValueError, OSError):
            raise ConfigError("invalid_config", "環境設定格式不正確，請在本機檢查 .env。") from None

    def validate_destination(self):
        # Exact official origin/path allowlist prevents leaking the key to another host.
        if self.provider.lower() != "iai" or self.base_url != BASE_URL:
            raise ConfigError("invalid_config", "此階段僅允許官方 iAI Base URL 與 iai Provider。")

    def require_key(self):
        self.validate_destination()
        key = self.api_key.get_secret_value().strip()
        if not key:
            raise ConfigError("missing_key", "尚未設定 API Key，請在本機 .env 填寫 LLM_API_KEY 或 IAI_API_KEY。")
        if any(c.isspace() for c in key) or len(key) > 4096:
            raise ConfigError("invalid_key", "API Key 格式不正確，請在本機檢查。")
        return key

    def require_model(self):
        self.require_key()
        if not self.model.strip():
            raise ConfigError("missing_model", "尚未設定 Model ID，請先查詢實際可用模型。")
        return self.model
