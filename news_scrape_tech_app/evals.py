"""第3回: stimuli + graders による簡易 Eval。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from news_scrape_tech_app.paths import EVAL_SUITES_YAML, GRADERS_YAML


def _graders_from_raw(raw: dict[str, Any] | None, suite_key: str | None) -> list[dict[str, Any]]:
    if suite_key:
        suites = (raw or {}).get("suites") or {}
        suite = suites.get(suite_key)
        if not suite:
            raise KeyError(f"未知の suite: {suite_key}")
        return list(suite.get("graders") or [])
    return list((raw or {}).get("graders") or [])


def load_graders(suite: str | None = None) -> list[dict[str, Any]]:
    if suite:
        raw = yaml.safe_load(EVAL_SUITES_YAML.read_text(encoding="utf-8"))
        return _graders_from_raw(raw, suite)
    raw = yaml.safe_load(GRADERS_YAML.read_text(encoding="utf-8"))
    return _graders_from_raw(raw, None)


def list_suites() -> dict[str, Any]:
    raw = yaml.safe_load(EVAL_SUITES_YAML.read_text(encoding="utf-8"))
    suites = raw.get("suites") or {}
    return {
        key: {
            "skill": v.get("skill"),
            "stimulus_id": v.get("stimulus_id"),
            "description": v.get("description"),
        }
        for key, v in suites.items()
    }


def run_eval_on_text(text: str, *, suite: str | None = None) -> dict[str, Any]:
    results = []
    passed = True
    for g in load_graders(suite):
        pat = g.get("fail_pattern")
        if not pat:
            continue
        if re.search(pat, text, re.IGNORECASE | re.DOTALL):
            passed = False
            results.append({"id": g["id"], "verdict": "FAIL", "name": g["name"], "hint": g.get("hint", "")})
        else:
            results.append({"id": g["id"], "verdict": "PASS", "name": g["name"]})
    out: dict[str, Any] = {"verdict": "PASS" if passed else "FAIL", "graders": results}
    if suite:
        out["suite"] = suite
    return out


def run_eval_on_file(path: Path, *, suite: str | None = None) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    out = run_eval_on_text(text, suite=suite)
    out["file"] = str(path)
    return out


_EP5_FIXTURES: list[tuple[str, str, str]] = [
    ("weekly-status-st04", "samples/ep5/weekly-status-before.md", "FAIL"),
    ("weekly-status-st04", "samples/ep5/weekly-status-after.md", "PASS"),
    ("release-note-st06", "samples/ep5/release-note-before.md", "FAIL"),
    ("release-note-st06", "samples/ep5/release-note-after.md", "PASS"),
    ("tech-article-summary-st10", "samples/ep5/tech-summary-before.md", "FAIL"),
    ("tech-article-summary-st10", "samples/ep5/tech-summary-after.md", "PASS"),
]


def verify_ep5_fixtures() -> dict[str, Any]:
    """第5回有料キット: 6本の期待 verdict を一括確認。"""
    from news_scrape_tech_app.paths import ROOT

    runs: list[dict[str, Any]] = []
    ok = True
    for suite, rel, expected in _EP5_FIXTURES:
        path = ROOT / rel
        got = run_eval_on_file(path, suite=suite)
        match = got["verdict"] == expected
        if not match:
            ok = False
        runs.append(
            {
                "suite": suite,
                "file": rel,
                "expected": expected,
                "verdict": got["verdict"],
                "ok": match,
            }
        )
    return {"verdict": "PASS" if ok else "FAIL", "runs": runs}