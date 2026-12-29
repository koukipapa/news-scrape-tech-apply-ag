from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
DATA = ROOT / "data"
SEED = DATA / "seed" / "copilot-agent-series.json"
AUTHOR_BRIEF = DATA / "author" / "brief.ndjson"
QUERY_LIBRARY = DATA / "library" / "queries.ndjson"
EPISODES_YAML = CONFIG / "episodes.yaml"
SOURCES_YAML = CONFIG / "sources.yaml"
GRADERS_YAML = CONFIG / "graders.yaml"
EVAL_SUITES_YAML = CONFIG / "eval_suites.yaml"
BEGINNER_TOUR_YAML = CONFIG / "beginner-tour.yaml"
SAMPLE_SUMMARY = ROOT / "samples" / "sample-summary.md"
OUT = ROOT / "out"