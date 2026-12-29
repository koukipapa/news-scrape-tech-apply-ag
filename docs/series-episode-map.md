# シリーズ第1回〜第5回 — アプリ機能マッピング

シリーズ名: **AIエージェントはどう進化するのか — GitHub Copilot 公式記事から読む**  
（`ai-article-collect-generate-ag` の `drafts/2026-12-27-note-series.md` と整合）

## 種子コーパス（第1回の5本）

| ID | テーマ | 記事 | シリーズ回 |
|----|--------|------|------------|
| S1 | Qubot | [Season Two learning loops](https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/) | 第2回の深掘り元 |
| S3 | Skills | [Copilot Skills employees use](https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/) | 第5回の主根拠 |
| S5 | Fusion routing | [Copilot Day FAQ](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/) | 第1回④（ルーティング） |
| S6 | Evals | [How to use evals](https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/) | 第3回の深掘り元 |
| S7 | Energy / bench | [Fusion energy on coding tasks](https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/) | 第4回の深掘り元 |

第1回無料稿は上記5本を **1記事に統合** した地図。本アプリでは **UI／JSON 上でも5テーマを分離**（混同防止）。

---

## 第1回 — 全体像 → `ingest` + `corpus`

**記事の約束:** 5本を個別に読む。統合ロードマップとして扱わない。

**アプリ:**

- `news-tech collect` — `config/sources.yaml` の RSS から `data/raw/YYYY-MM-DD/items.json`
- `data/seed/copilot-agent-series.json` — 上記 S1,S3,S5,S6,S7 のメタ（固定教材）
- `corpus.build_view()` — ダッシュボード用「5カード」ビュー（テーマ・URL・episode_hint）
- **技術を活かす:** 収集結果とシードを突合し、「今日拾った記事がシリーズのどれに近いか」をタグ付け（断定ではなく `match_hint`）

---

## 第2回 — 学習ループ → `learning_loop` + `author`

**記事の約束:** モデル再学習ではなく、クエリライブラリ＋ログ分析＋PR 改善。

**アプリ:**

| Qubot のループ | 個人／小チーム向けの対応 |
|----------------|--------------------------|
| 夜間クエリ履歴ライブラリ | `data/library/queries.ndjson` — 検索式・期待出力を1行ずち蓄積 |
| 週次セッションログ分析 | `data/sessions/*.ndjson` — CLI 操作・要約生成ログを週次で `learning_loop.suggest_improvements()` |
| PR 提案 | `out/improvements-YYYY-MM-DD.md` — Skill 更新案・著者ブリフ追記案（自動 PR はしない） |

**著者の考え:** `data/author/brief.ndjson` — あなたが記事を書きながら得たメモ。第2回以降の `suggest_improvements` がここを参照する（親パイプラインに無かった層）。

---

## 第3回 — Evals → `evals`

**記事の約束:** stimuli と graders で期待を固定し、Skill 改善を繰り返す。

**アプリ:**

- `config/graders.yaml` — 例: 学習≠再学習の混同、Wh と成功率の混同、製品混同
- `config/eval_suites.yaml` — 第5回有料キット用3 suite（正規表現 grader）
- `news-tech eval run --file …` — デフォルトは `graders.yaml`
- `news-tech eval run --file … --suite weekly-status-st04` など — suite 別検査
- `news-tech eval suites` / `news-tech eval verify-ep5` — 一覧と6本一括確認
- 将来: 生成要約をパイプライン出力から自動投入

---

## 第4回 — ベンチの読み方 → `bench_labels`

**記事の約束:** 成功率は試行結果、Wh は推定、スナップショット日を明示。

**アプリ:**

- `bench_labels.parse_claim()` — 表形式の数値を `metric_kind`: `trial_success` | `estimated_wh` | `cost_per_trial` | `point_estimate_range` に分類
- `news-tech bench demo` — [S7] の代表行をデモ表示（再計算しない）

---

## 第5回 — 実践キット → `skills_kit`

**記事の約束（有料回）:** SKILL.md ひな型、Eval チェック表、1改善サイクル記録。新事実なし。

**アプリ:**

- `news-tech kit scaffold --slug NAME` → `out/skills/NAME/SKILL.md`、 `out/evals/NAME-checklist.md`、 `out/cycles/NAME-cycle-01.md`
- Copilot 向け文言は **「例」ラベル**付き。Cursor 等へは「考え方のみ移植」と明記（親の paid draft と同じ境界）

---

## データフロー（5回を一周する）

```mermaid
flowchart LR
  subgraph ep1 [第1回]
    RSS[RSS ingest]
    SEED[5本シード corpus]
  end
  subgraph ep2 [第2回]
    LIB[query library]
    AUTH[author brief]
  end
  subgraph ep3 [第3回]
    EV[evals graders]
  end
  subgraph ep4 [第4回]
    BN[bench labels]
  end
  subgraph ep5 [第5回]
    KIT[skills kit]
  end
  RSS --> SEED
  SEED --> AUTH
  AUTH --> LIB
  LIB --> EV
  EV --> KIT
  SEED --> BN
```

---

## 親リポジトリとの接続

- 記事正本: `koukipapa/ai-article-collect-generate-ag` の `drafts/2026-12-27-readable.md` 等
- 本アプリは **記事を自動生成しない** 代わりに、シリーズで説いた **運用技術** を実行可能な形にする