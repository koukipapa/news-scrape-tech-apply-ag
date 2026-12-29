from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from news_scrape_tech_app import author, bench_labels, corpus, evals, ingest, learning_loop, skills_kit
from news_scrape_tech_app.serve import run_server


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ニューススクレイピングと技術を実際に活かすアプリ（シリーズ第1〜5回）"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_collect = sub.add_parser("collect", help="第1回: RSS 収集")
    p_collect.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))

    sub.add_parser("corpus", help="第1回: 5本シードコーパス表示")

    p_author = sub.add_parser("author", help="第2回: 著者ブリーフ")
    p_author_sub = p_author.add_subparsers(dest="author_cmd", required=True)
    p_a_add = p_author_sub.add_parser("add")
    p_a_add.add_argument("--text", required=True)
    p_a_add.add_argument("--tags", nargs="*", default=[])

    p_lib = sub.add_parser("library", help="第2回: クエリライブラリ")
    p_lib_sub = p_lib.add_subparsers(dest="lib_cmd", required=True)
    p_l_add = p_lib_sub.add_parser("add")
    p_l_add.add_argument("--query", required=True)
    p_l_add.add_argument("--expected", default="")

    sub.add_parser("improve", help="第2回: 改善提案 Markdown")

    p_eval = sub.add_parser("eval", help="第3回: graders")
    p_eval_sub = p_eval.add_subparsers(dest="eval_cmd", required=True)
    p_e_run = p_eval_sub.add_parser("run")
    p_e_run.add_argument("--file", type=Path, required=True)
    p_e_run.add_argument("--suite", default=None, help="第5回: eval_suites.yaml のキー（例 weekly-status-st04）")
    p_eval_sub.add_parser("suites", help="第5回: 検証済み suite 一覧")
    p_eval_sub.add_parser("verify-ep5", help="第5回: samples/ep5 の6本を期待どおり採点するか確認")

    p_bench = sub.add_parser("bench", help="第4回: ベンチラベルデモ")
    p_bench_sub = p_bench.add_subparsers(dest="bench_cmd")
    p_bench_sub.add_parser("demo", help="[S7] 代表行と読み方ガイド")

    p_kit = sub.add_parser("kit", help="第5回: Skills キット")
    p_kit_sub = p_kit.add_subparsers(dest="kit_cmd", required=True)
    p_k_sc = p_kit_sub.add_parser("scaffold")
    p_k_sc.add_argument("--slug", required=True)

    p_serve = sub.add_parser("serve", help="ダッシュボード")
    p_serve.add_argument("--port", type=int, default=8780)

    args = parser.parse_args()

    if args.cmd == "collect":
        out = ingest.collect_for_date(args.date)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif args.cmd == "corpus":
        print(json.dumps(corpus.build_corpus_view(), ensure_ascii=False, indent=2))
    elif args.cmd == "author":
        row = author.append_brief(args.text, tags=args.tags)
        learning_loop.log_session("author_brief", args.text[:80])
        print(json.dumps(row, ensure_ascii=False, indent=2))
    elif args.cmd == "library":
        row = learning_loop.append_query(args.query, args.expected)
        learning_loop.log_session("library_add", args.query[:80])
        print(json.dumps(row, ensure_ascii=False, indent=2))
    elif args.cmd == "improve":
        print(learning_loop.suggest_improvements())
    elif args.cmd == "eval":
        if args.eval_cmd == "suites":
            print(json.dumps(evals.list_suites(), ensure_ascii=False, indent=2))
        elif args.eval_cmd == "verify-ep5":
            print(json.dumps(evals.verify_ep5_fixtures(), ensure_ascii=False, indent=2))
        else:
            print(json.dumps(evals.run_eval_on_file(args.file, suite=args.suite), ensure_ascii=False, indent=2))
    elif args.cmd == "bench":
        if getattr(args, "bench_cmd", None) not in (None, "demo"):
            p_bench.error("不明な bench サブコマンドです（demo のみ）")
        print(json.dumps(bench_labels.demo_view(), ensure_ascii=False, indent=2))
    elif args.cmd == "kit":
        print(json.dumps(skills_kit.scaffold(args.slug), ensure_ascii=False, indent=2))
    elif args.cmd == "serve":
        run_server(args.port)