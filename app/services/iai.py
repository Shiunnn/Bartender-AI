"""Explicit iAI HTTP contract. No SDK assumptions and no automatic retries."""
import asyncio
import json
import logging
import re
import time

import httpx
from pydantic import ValidationError

from app.config import Settings
from app.schemas.llm import ChatRequest, Message, FlavorProbe

logger = logging.getLogger("bartender.iai")
SYSTEM = "你是一位專業調酒顧問，請使用台灣繁體中文回答。"
MAX_BYTES = 1_048_576


class ServiceError(Exception):
    def __init__(self, code, message, public_status=502, upstream_status=None):
        super().__init__(message)
        self.code = code
        self.public_status = public_status
        self.upstream_status = upstream_status


def clean_text(text: str, key: str) -> str:
    text = text.replace(key, "[已遮蔽]") if key else text
    text = re.sub(r"(?i)Bearer\s+\S+", "Bearer [已遮蔽]", text)
    text = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{16,})\b", "[已遮蔽]", text)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[已遮蔽電子郵件]", text)
    return text


def http_error(status):
    code, message, public = {
        401: ("authentication", "API Key 無效或已失效，請在本機確認。", 502),
        403: ("permission", "此金鑰沒有服務或模型存取權限。", 502),
        404: ("not_found", "找不到端點或指定模型，請核對官方文件與模型清單。", 502),
        429: ("rate_limit", "服務額度或請求頻率受限，請稍後確認用量。", 503),
    }.get(status, ("upstream", "學校服務暫時無法完成請求。", 502))
    return ServiceError(code, message, public, status)


def parse_flavor(text: str) -> FlavorProbe:
    try:
        # No fence stripping or substring extraction: extra prose must fail visibly.
        result = FlavorProbe.model_validate_json(text)
        if any(not item.strip() or len(item) > 100 for item in result.ingredients):
            raise ValueError
        return result
    except (ValidationError, ValueError):
        raise ServiceError("invalid_json", "模型輸出不是符合指定欄位與型別的 JSON。") from None


class IAIService:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self.settings = settings
        self.client = client

    async def _request(self, method, path, body=None):
        key = self.settings.require_key()
        started = time.perf_counter()
        headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}

        async def send(client):
            async with client.stream(method, self.settings.base_url + path,
                                     headers=headers, json=body,
                                     timeout=self.settings.timeout, follow_redirects=False) as response:
                status = response.status_code
                if status != 200:
                    raise http_error(status)
                data = bytearray()
                async for part in response.aiter_bytes():
                    data.extend(part)
                    if len(data) > MAX_BYTES:
                        raise ServiceError("response_size", "學校服務回應超過允許大小。", upstream_status=status)
                try:
                    payload = json.loads(data)
                    if not isinstance(payload, dict):
                        raise ValueError
                except (ValueError, UnicodeError, RecursionError):
                    raise ServiceError("response_format", "學校服務未回傳預期的 JSON 物件。", upstream_status=status) from None
                return payload, status

        try:
            async with asyncio.timeout(self.settings.timeout):
                if self.client is not None:
                    payload, status = await send(self.client)
                else:
                    async with httpx.AsyncClient(trust_env=False, follow_redirects=False) as client:
                        payload, status = await send(client)
        except (httpx.TimeoutException, TimeoutError):
            error = ServiceError("timeout", "學校服務回應逾時，未自動重送請求。", 504)
            error.method = method
            error.endpoint = self.settings.base_url + path
            raise error from None
        except httpx.RequestError:
            error = ServiceError("network", "無法連線至學校服務，請確認網路或校方連線條件。", 503)
            error.method = method
            error.endpoint = self.settings.base_url + path
            raise error from None
        except ServiceError as error:
            error.method = method
            error.endpoint = self.settings.base_url + path
            raise
        finally:
            # No URLs, headers, request bodies, response text or exception strings.
            logger.info("iai_request method=%s path=%s elapsed=%.3f", method, path, time.perf_counter() - started)
        return payload, status

    async def models(self):
        started = time.perf_counter()
        attempts = []
        method = "GET"
        try:
            body, status = await self._request(method, "/v1/models")
        except ServiceError as error:
            if error.upstream_status != 405:
                raise
            attempts.append({"method": "GET", "status": 405})
            method = "POST"
            try:
                body, status = await self._request(method, "/v1/models")
            except ServiceError as fallback_error:
                fallback_error.attempts = attempts + [{"method": "POST", "status": fallback_error.upstream_status}]
                raise
        attempts.append({"method": method, "status": status})
        items = body.get("data")
        if not isinstance(items, list) or len(items) > 500:
            raise ServiceError("response_format", "模型清單的 data 欄位格式不正確。")
        safe = []
        key = self.settings.require_key()
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not (0 < len(item["id"]) <= 128):
                raise ServiceError("response_format", "模型清單包含無效的 Model ID。")
            model_id = item["id"]
            if clean_text(model_id, key) != model_id or any(c.isspace() for c in model_id):
                raise ServiceError("response_format", "模型識別碼包含不應公開的內容。")
            name = item.get("name", model_id)
            safe.append({"id": model_id, "name": clean_text(name[:200], key) if isinstance(name, str) else model_id})
        return {"data": safe, "method": method, "http_status": status, "attempts": attempts,
                "elapsed_seconds": round(time.perf_counter() - started, 3)}

    async def chat(self, prompt: str, *, capture_incomplete: bool = False):
        model = self.settings.require_model()
        request = ChatRequest(model=model, messages=[Message(role="system", content=SYSTEM), Message(role="user", content=prompt)])
        started = time.perf_counter()
        body, status = await self._request("POST", "/v1/chat/completions", request.model_dump())
        try:
            choice = body["choices"][0]
            text = choice["message"]["content"]
            complete = choice.get("finish_reason") not in {"length", "content_filter"}
            if not isinstance(text, str) or not text.strip() or (not complete and not capture_incomplete):
                raise ValueError
            usage = body.get("usage")
            # Only copy integer usage counters, not arbitrary upstream fields.
            usage = {k: v for k, v in usage.items() if k in {"prompt_tokens", "completion_tokens", "total_tokens"} and type(v) is int and v >= 0} if isinstance(usage, dict) else None
            key = self.settings.require_key()
            actual_model = body.get("model")
            return {"requested_model": model, "response_model": clean_text(actual_model[:128], key) if isinstance(actual_model, str) else None,
                    "text": clean_text(text, key), "usage": usage, "http_status": status,
                    "finish_reason": choice.get("finish_reason") if choice.get("finish_reason") in {"stop", "length", "content_filter", "tool_calls", "function_call"} else None,
                    "complete": complete,
                    "elapsed_seconds": round(time.perf_counter() - started, 3),
                    "response_structure": {"choices": "list", "choices[0].message.content": "string", "usage_present": isinstance(body.get("usage"), dict)}}
        except (KeyError, IndexError, TypeError, ValueError):
            raise ServiceError("response_format", "模型回應缺少有效文字，或輸出已截斷／被過濾。", upstream_status=status) from None
