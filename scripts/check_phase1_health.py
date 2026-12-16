"""Verify the running loopback app without making any school API request."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import httpx


def main():
    result = {"source": "local_fastapi_health", "url": "http://127.0.0.1:8000/health",
              "recorded_at": datetime.now(timezone.utc).isoformat(), "school_api_called": False}
    try:
        with httpx.Client(trust_env=False, follow_redirects=False, timeout=5) as client:
            response = client.get(result["url"])
        result["http_status"] = response.status_code
        data = response.json()
        result["status"] = "passed" if response.status_code == 200 and data == {"status": "ok", "phase": 1} else "failed"
        result["matches_expected_health"] = result["status"] == "passed"
    except (httpx.RequestError, ValueError):
        result.update(status="failed", error="無法取得正確的本機健康狀態；請先啟動 FastAPI。")
    path = Path(__file__).resolve().parents[1] / "outputs/phase1/health_check.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
