# ニューススクレイピングと技術を実際に活かすアプリ

英語の技術ニュースを **収集（スクレイピング／RSS）** し、**要約して終わり** にしない。**シリーズ第1回〜第5回**（GitHub Copilot 公式5本 × エージェント運用）で説いた考え方を、そのまま **アプリの機能** に落とし込んだプロトタイプです。

親プロジェクト（記事生成パイプライン）との違い:

| 親（ai-article-collect-generate-ag） | 本アプリ |
|--------------------------------------|----------|
| ソース拘束の記事を生成 | **著者ブリーフ** と **改善ループ** を入力に含める |
| 新事実追加を抑える監査中心 | **Evals・Skill テンプレ** で **自分の運用** を回す |
| チャット依存の手直し | **CLI／API** で回数を溜め、次の収集に反映 |

## シリーズ第1回〜第5回 → 機能対応表

| 回 | 記事テーマ（note シリーズ） | 本アプリのモジュール | やること |
|----|------------------------------|----------------------|----------|
| **1** | GitHub公式5本の全体像（混同禁止） | `ingest` + `corpus` | RSS 収集、5テーマを **別カード** で表示、`[Sx]`・URL・確認状態 |
| **2** | Qubot・学習ループ（再学習≠運用改善） | `learning_loop` | 夜間 **検索クエリライブラリ**、週次 **セッションログ → 改善候補**、著者メモ蓄積 |
| **3** | Evals で品質を評価 | `evals` | stimuli（入力例）と graders（Lint ルール）で **要約・著者文** を採点 |
| **4** | ベンチ・コスト・Wh 推定の読み方 | `bench_labels` | 数値を **試行結果／推定 Wh／スナップショット日** にラベル分けして表示 |
| **5** | Skills×Evals 実践キット（有料回相当） | `skills_kit` | `SKILL.md` ひな型、Eval チェック表、1改善サイクル記録を出力 |

詳細: [docs/series-episode-map.md](docs/series-episode-map.md)

## クイックスタート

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

# 第4回: ベンチ数値のラベル付けデモ
news-tech bench demo

# 第5回: Skill／Eval テンプレを out/ に生成
news-tech kit scaffold --slug my-weekly-report

# ダッシュボード（第1回コーパス＋回別ステータス）
news-tech serve --port 8780
```

ブラウザ: http://127.0.0.1:8780/

## 設定

- `config/sources.yaml` — 収集 RSS
- `config/episodes.yaml` — 第1〜5回とモジュール・シード記事 ID の対応
- `data/author/brief.ndjson` — あなたの考え（第2回以降の入力）

## ライセンス

MIT（プロトタイプ）