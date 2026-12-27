"""簡易ダッシュボード — 第1〜5回モジュールの状態一覧。"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import yaml

from news_scrape_tech_app.author import load_briefs
from news_scrape_tech_app.bench_labels import demo_view
from news_scrape_tech_app.corpus import build_corpus_view
from news_scrape_tech_app.learning_loop import load_queries
from news_scrape_tech_app.paths import EPISODES_YAML


def dashboard_payload() -> dict[str, Any]:
    episodes = yaml.safe_load(EPISODES_YAML.read_text(encoding="utf-8"))
    return {
        "title": "ニューススクレイピングと技術を実際に活かすアプリ",
        "episodes": episodes.get("episodes"),
        "corpus": build_corpus_view(),
        "author_brief_count": len(load_briefs()),
        "query_library_count": len(load_queries()),
        "bench_demo": demo_view(),
    }


HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8"/>
  <title>news-scrape-tech-apply</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 1.5rem; max-width: 960px; }}
  </style>
</head>
<body>
  <h1 id="title"></h1>
  <p>シリーズ第1〜5回 ↔ モジュール対応ダッシュボード</p>
  <h2>第1回 — 5本コーパス</h2>
  <div id="cards"></div>
  <h2>回別ステータス</h2>
  <pre id="episodes"></pre>
  <h2>第2回 — 蓄積</h2>
  <pre id="counts"></pre>
  <h2>第4回 — ベンチラベルデモ</h2>
  <pre id="bench"></pre>
  <script>
    fetch('/api/dashboard').then(r => r.json()).then(d => {{
      document.getElementById('title').textContent = d.title;
      const cards = d.corpus.cards.map(c =>
        `<article style="border:1px solid #ccc;padding:12px;margin:8px 0">
          <strong>${{c.id}}</strong> ${{c.theme}} — 深掘り第${{c.deep_dive_episode}}回<br/>
          <a href="${{c.url}}">${{c.title}}</a>
        </article>`).join('');
      document.getElementById('cards').innerHTML = cards;
      document.getElementById('episodes').textContent = JSON.stringify(d.episodes, null, 2);
      document.getElementById('counts').textContent =
        `著者ブリーフ: ${{d.author_brief_count}} / クエリライブラリ: ${{d.query_library_count}}`;
      document.getElementById('bench').textContent = JSON.stringify(d.bench_demo, null, 2);
    }});
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/dashboard":
            body = json.dumps(dashboard_payload(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def log_message(self, fmt: str, *args: object) -> None:
        return


def run_server(port: int = 8780) -> None:
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"http://127.0.0.1:{port}/")
    server.serve_forever()