"""第1回: RSS 収集（ニューススクレイピングの入口）。"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import feedparser
import httpx
import yaml

from news_scrape_tech_app.corpus import tag_rss_items
from news_scrape_tech_app.paths import ROOT, SOURCES_YAML


def load_rss_config() -> list[dict[str, str]]:
    raw = yaml.safe_load(SOURCES_YAML.read_text(encoding="utf-8"))
    return list(raw.get("rss") or [])


def fetch_feed(url: str, timeout: float = 25.0) -> feedparser.FeedParserDict:
    headers = {"User-Agent": "news-scrape-tech-apply/0.1 (+RSS; episode-1)"}
    with httpx.Client(timeout=timeout, headers=headers, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
    return feedparser.parse(resp.text)


def collect_for_date(date_str: str, max_per_feed: int = 12) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    errors: list[str] = []
    for feed in load_rss_config():
        fid = feed["id"]
        try:
            parsed = fetch_feed(feed["url"])
            for entry in (parsed.entries or [])[:max_per_feed]:
                link = entry.get("link") or ""
                items.append(
                    {
                        "feed_id": fid,
                        "title": entry.get("title", "").strip(),
                        "url": link,
                        "published": entry.get("published", ""),
                        "lang": feed.get("lang", "en"),
                    }
                )
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{fid}: {exc}")

    tagged = tag_rss_items(items)
    payload = {
        "date": date_str,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "collector": "news_scrape_tech_app.ingest",
        "items": tagged,
        "errors": errors,
    }
    out_dir = ROOT / "data" / "raw" / date_str
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "items.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"path": str(path), "count": len(tagged), "errors": errors}


def load_latest_collect(max_items: int = 8) -> dict[str, Any] | None:
    raw_root = ROOT / "data" / "raw"
    if not raw_root.is_dir():
        return None
    dates = sorted((p.name for p in raw_root.iterdir() if p.is_dir()), reverse=True)
    for day in dates:
        path = raw_root / day / "items.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        items = list(data.get("items") or [])[:max_items]
        return {
            "date": data.get("date", day),
            "path": str(path),
            "preview": items,
            "total": len(data.get("items") or []),
            "errors": data.get("errors") or [],
        }
    return None