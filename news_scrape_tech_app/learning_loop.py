"""第2回: Qubot 型 — クエリライブラリ＋週次改善提案。"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from news_scrape_tech_app.author import load_briefs
from news_scrape_tech_app.paths import OUT, QUERY_LIBRARY, ROOT


def append_query(query: str, expected_output: str = "") -> dict:
    QUERY_LIBRARY.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "query": query.strip(),
        "expected_output": expected_output.strip(),
    }
    with QUERY_LIBRARY.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def load_queries(limit: int = 100) -> list[dict]:
    if not QUERY_LIBRARY.is_file():
        return []
    lines = QUERY_LIBRARY.read_text(encoding="utf-8").strip().splitlines()
    return [json.loads(ln) for ln in lines if ln.strip()][-limit:]


def log_session(action: str, detail: str = "") -> Path:
    sessions = ROOT / "data" / "sessions"
    sessions.mkdir(parents=True, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = sessions / f"{day}.ndjson"
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "detail": detail,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


def suggest_improvements() -> str:
    """週次ログ分析のスタブ — 著者ブリーフとライブラリ件数から Markdown 提案。"""
    briefs = load_briefs()
    queries = load_queries()
    lines = [
        "# 改善候補（第2回・学習ループ）",
        "",
        f"- クエリライブラリ: **{len(queries)}** 件",
        f"- 著者ブリーフ: **{len(briefs)}** 件",
        "",
        "## PR 相当の提案（自動・要人間確認）",
    ]
    if briefs:
        last = briefs[-1]["text"][:200]
        lines.append(f"- 著者メモを Skill の「いつ使うか」に反映検討: 「{last}…」")
    if len(queries) >= 3:
        lines.append("- ライブラリが3件以上: Evals（第3回）で stimuli に転用可能")
    if not briefs and not queries:
        lines.append("- `news-tech author add` と `news-tech library add` から開始")
    lines.append("")
    lines.append("_モデル再学習ではなく、手順・プロンプト・Skill の差分で回す（Qubot [S1] の読み方）_")
    OUT.mkdir(parents=True, exist_ok=True)
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = OUT / f"improvements-{date}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)