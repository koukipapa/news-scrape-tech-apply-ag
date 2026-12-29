# ニューススクレイピングと技術を実際に活かすアプリ

**一気通貫の収集・応用量産の正本は親リポジトリ** [ai-article-collect-generate-ag](https://github.com/koukipapa/ai-article-collect-generate-ag)（`make scrape` / `docs/08-応用記事一気通貫.md`）です。

本リポジトリは、親で量産した応用記事を **実際に回す運用ループ**（著者ブリーフ・Evals・Skill キット）と、**シリーズ第1〜5回**の機能デモです。

| 親（応用量産） | 本アプリ |
|----------------|----------|
| 大手HP＋GitHub/Zenn/note 収集 → 応用稿最大5本/日 | **著者ブリーフ** と **改善ループ** を蓄積 |
| `applied-article-writer` + 監査 | **Evals・Skill テンプレ** で手元の品質を回す |

## シリーズ第1回〜第5回 → 機能対応表

| 回 | 記事テーマ（note シリーズ） | 本アプリのモジュール | やること |
|----|------------------------------|----------------------|----------|
| **1** | GitHub公式5本の全体像（混同禁止） | `ingest` + `corpus` | RSS 収集、5テーマを **別カード** で表示、`[Sx]`・URL・確認状態 |
| **2** | Qubot・学習ループ（再学習≠運用改善） | `learning_loop` | 夜間 **検索クエリライブラリ**、週次 **セッションログ → 改善候補**、著者メモ蓄積 |
| **3** | Evals で品質を評価 | `evals` | stimuli（入力例）と graders（Lint ルール）で **要約・著者文** を採点 |
| **4** | ベンチ・コスト・Wh 推定の読み方 | `bench_labels` | 数値を **試行結果／推定 Wh／スナップショット日** にラベル分けして表示 |
| **5** | Skills×Evals 実践キット | `skills_kit` / `eval verify-ep5` | [無料・第5回](https://note.com/echo_tonari2026/n/nca8ab0c5659b)／[有料・実践キット（980円）](https://note.com/echo_tonari2026/n/nc15480aeb08d) |

詳細: [docs/series-episode-map.md](docs/series-episode-map.md)

## クイックスタート

**有料キット（note）再現:** `main` の `beb95a064bdb3ec9b5c09339b9f3c4d273eff43a` 以降で `news-tech eval verify-ep5` が PASS になることを想定しています。Python **3.11+**。

```bash
cd news-scrape-tech-apply-ag
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# 第1回: 収集（RSS）＋シード5本のコーパス表示
news-tech collect --date $(date +%Y-%m-%d)

# 第2回: 著者ブリーフを追記
news-tech author add --text "Qubotの学習は fine-tune ではなく PR で回す運用だと理解した"

# 第3回: Evals（内蔵 grader で readable 風テキストを検査）
news-tech eval run --file samples/sample-summary.md

# 第5回有料キット: 検証済み3題材（before=FAIL / after=PASS）
news-tech eval suites
news-tech eval verify-ep5   # 6本を一括確認（記事掲載の検証コマンド）
news-tech eval run --file samples/ep5/weekly-status-before.md --suite weekly-status-st04
news-tech eval run --file samples/ep5/weekly-status-after.md --suite weekly-status-st04

# 第4回: ベンチ数値のラベル付けデモ
news-tech bench demo

# 第5回: Skill／Eval テンプレを out/ に生成
news-tech kit scaffold --slug my-weekly-report

# ダッシュボード（中学生向けツアー＋第1〜5回タブ）
news-tech serve --port 8780
```

ブラウザ: http://127.0.0.1:8780/ — 「① わかる？」タブに `config/beginner-tour.yaml` の説明があります。コードを直したあとは **serve を再起動** してください。

## 設定

- `config/sources.yaml` — 収集 RSS
- `config/episodes.yaml` — 第1〜5回とモジュール・シード記事 ID の対応
- `data/author/brief.ndjson` — あなたの考え（第2回以降の入力）

## ライセンス

MIT（プロトタイプ）