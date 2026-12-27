"""第1回: 5本シードコーパス — テーマ混同禁止のビュー。"""

from __future__ import annotations

import json
import re
from typing import Any

from news_scrape_tech_app.paths import SEED


def load_seed() -> dict[str, Any]:
    return json.loads(SEED.read_text(encoding="utf-8"))


def build_corpus_view() -> dict[str, Any]:
    seed = load_seed()
    cards = []
    for s in seed["sources"]:
        cards.append(
            {
                "id": s["id"],
                "theme": s["theme"],
                "title": s["title"],
                "url": s["url"],
                "published": s["published"],
                "deep_dive_episode": s["episode_hint"],
                "conflation_warning": "単独テーマ。他 ID と統合ロードマップとして扱わない。",
            }
        )
    return {
        "series": seed["series"],
        "episode_1_role": "5カード横並び — 第1回無料稿と同じ地図",
        "cards": cards,
    }


def tag_rss_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """収集記事をシード URL／キーワードで弱くタグ（第1回の『なぜこの5本か』の自動補助）。"""
    seed = load_seed()
    keywords: dict[str, list[str]] = {
        "S1": ["qubot"],
        "S3": ["skills", "skill.md"],
        "S5": ["fusion", "routing", "copilot day"],
        "S6": ["eval"],
        "S7": ["energy", "terminal-bench", "wh"],
    }
    tagged = []
    for item in items:
        blob = f"{item.get('title', '')} {item.get('url', '')}".lower()
        hints: list[str] = []
        for s in seed["sources"]:
            src_id = s["id"]
            if s["url"].rstrip("/") in (item.get("url") or ""):
                hints.append(src_id)
        for src_id, kws in keywords.items():
            if any(re.search(re.escape(k), blob) for k in kws):
                if src_id not in hints:
                    hints.append(src_id)
        tagged.append({**item, "series_match_hint": hints or None})
    return tagged