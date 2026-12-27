"""第4回: ベンチ数値の種類ラベル（再計算しない）。"""

from __future__ import annotations

from typing import Any

# [S7] 代表行 — 記事第4回・readable §5 と同じ読み分け
S7_DEMO_ROWS: list[dict[str, Any]] = [
    {
        "label": "Copilot Fusion Max",
        "trial_success": "235 / 330",
        "success_rate": "71.2%",
        "metric_kind_success": "trial_result",
        "estimated_wh": 471,
        "metric_kind_wh": "model_estimate_not_datacenter_telemetry",
        "cost_per_trial_usd": 6.02,
        "metric_kind_cost": "reported_mean_per_trial",
    },
    {
        "label": "次点 Claude Code Opus 5.5 Max (2026-11-19 snapshot)",
        "trial_success": "217 / 330",
        "success_rate": "65.8%",
        "metric_kind_success": "trial_result",
        "estimated_wh": 800,
        "metric_kind_wh": "model_estimate_not_datacenter_telemetry",
        "cost_per_trial_usd": 14.30,
        "metric_kind_cost": "reported_mean_per_trial",
    },
]

S7_META = {
    "benchmark": "Terminal-Bench 4.1",
    "trials": "66 tasks × 5 runs = 330",
    "leaderboard_snapshot": "2026-11-19",
    "source_id": "S7",
    "episode": 4,
}


def demo_view() -> dict[str, Any]:
    return {"meta": S7_META, "rows": S7_DEMO_ROWS, "reading_guide": [
        "成功率・成功数 → 試行結果",
        "Wh → 推定（トークン+PUE）。実測テレメトリではない",
        "コスト → 試行あたり平均として報告された値",
        "41% 削減 → 点推定。36–46% は Monte Carlo レンジ（原文どおり要約のみ）",
    ]}