"""第3回: stimuli + graders による簡易 Eval。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from news_scrape_tech_app.paths import GRADERS_YAML


def load_graders() -> list[dict[str, Any]]:
    raw = yaml.safe_load(GRADERS_YAML.read_text(encoding="utf-8"))
    return list(raw.get("graders") or [])


def run_eval_on_text(text: str) -> dict[str, Any]:
    results = []
    passed = True
    for g in load_graders():
        pat = g.get("fail_pattern")
        if not pat:
            continue
        if re.search(pat, text, re.IGNORECASE | re.DOTALL):
            passed = False
            results.append({"id": g["id"], "verdict": "FAIL", "name": g["name"], "hint": g.get("hint", "")})
        else:
            results.append({"id": g["id"], "verdict": "PASS", "name": g["name"]})
    return {"verdict": "PASS" if passed else "FAIL", "graders": results}


def run_eval_on_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    out = run_eval_on_text(text)
    out["file"] = str(path)
    return out