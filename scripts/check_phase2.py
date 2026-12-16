"""One real iAI call, fixed public ingredients only. Never print raw replies."""
import asyncio
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import ROOT, ConfigError, Settings
from app.services.iai import ServiceError
from app.services.recommend import Preferences, recommend


def save(prompt, answer):
    dest = ROOT / "outputs/phase2" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    dest.mkdir(parents=True)
    raw = json.dumps(dict(prompt=prompt, response=answer), ensure_ascii=False).encode()
    (dest / "real.json").write_bytes(raw)
    print(dest.name, "HTTP", answer["http_status"], "SHA256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    pref = Preferences(ingredients=["Gin", "Triple Sec", "檸檬汁", "蘇打水", "蔓越莓汁"],
                       flavor="清爽酸甜，請包含白色佳人與一款創意特調", occasion="朋友聚會")
    try:
        results = asyncio.run(recommend(pref, Settings.load(), save))
    except (ServiceError, ConfigError) as exc:
        sys.exit(f"{exc.code} {exc}" if exc.code == "invalid_recipe" else exc.code)
    print([(d.id or "creative", d.match) for d in results])
    if not (1 < len(results) <= 3 and all(d.ready for d in results)
            and {"white-lady", None} <= {d.id for d in results}):
        sys.exit("INCOMPLETE")
    print("PHASE 2 REAL PASS")
