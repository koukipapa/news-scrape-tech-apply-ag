"""第5回: Skills × Eval × 1改善サイクル — テンプレ出力（有料回相当）。"""

from __future__ import annotations

from pathlib import Path

from news_scrape_tech_app.paths import OUT


def scaffold(slug: str) -> dict[str, str]:
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in slug).strip("-") or "skill"
    skill_dir = OUT / "skills" / safe
    eval_dir = OUT / "evals"
    cycle_dir = OUT / "cycles"
    skill_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)
    cycle_dir.mkdir(parents=True, exist_ok=True)

    skill_md = skill_dir / "SKILL.md"
    skill_md.write_text(
        f"""# Skill: {safe}（例・読者が埋める）

> 第5回キット — 根拠は [S3] Copilot Skills。Cursor 等へ移植する場合は「考え方のみ」。

## いつ使うか（例）
- （あなたの繰り返しタスクを1つ書く）

## 入力
- （形式）

## 手順（例）
1. …
2. …

## 出力形式
- （期待する Markdown / ファイル）

## 例外
- （止める条件）
""",
        encoding="utf-8",
    )

    checklist = eval_dir / f"{safe}-checklist.md"
    checklist.write_text(
        f"""# Eval チェックリスト — {safe}

[S6] 手順に対応する Yes/No（新事実は書かない）

| ステップ | 完了 |
|----------|------|
| ジョブ／対象 Skill を1つに限定した | ☐ |
| stimuli（正常・境界・誤回答）を3件書いた | ☐ |
| graders で合格ラインを固定した | ☐ |
| 1回改善して再実行した | ☐ |
| クレジット・承認フローを確認した | ☐ |
""",
        encoding="utf-8",
    )

    cycle = cycle_dir / f"{safe}-cycle-01.md"
    cycle.write_text(
        f"""# 改善サイクル 01 — {safe}

| 項目 | メモ |
|------|------|
| 実行日 | |
| Skill バージョン | |
| Eval 結果 | PASS / FAIL |
| 差分（何を直したか） | |
| 次の stimuli 追加 | |
""",
        encoding="utf-8",
    )

    return {
        "skill": str(skill_md),
        "checklist": str(checklist),
        "cycle": str(cycle),
    }