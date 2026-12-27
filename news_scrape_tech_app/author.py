"""第2回: 著者ブリーフ — あなたの考えを蓄積（親パイプラインに無かった入力層）。"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from news_scrape_tech_app.paths import AUTHOR_BRIEF


def append_brief(text: str, *, tags: list[str] | None = None) -> dict:
    AUTHOR_BRIEF.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "text": text.strip(),
        "tags": tags or [],
    }
    with AUTHOR_BRIEF.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def load_briefs(limit: int = 50) -> list[dict]:
    if not AUTHOR_BRIEF.is_file():
        return []
    lines = AUTHOR_BRIEF.read_text(encoding="utf-8").strip().splitlines()
    rows = [json.loads(ln) for ln in lines if ln.strip()]
    return rows[-limit:]