"""簡易ダッシュボード — 第1〜5回モジュールの状態一覧（中学生向けツアー付き）。"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import yaml

from news_scrape_tech_app.author import load_briefs
from news_scrape_tech_app.bench_labels import demo_view
from news_scrape_tech_app.corpus import build_corpus_view
from news_scrape_tech_app.evals import run_eval_on_file
from news_scrape_tech_app.ingest import load_latest_collect
from news_scrape_tech_app.learning_loop import load_queries
from news_scrape_tech_app.paths import BEGINNER_TOUR_YAML, EPISODES_YAML, SAMPLE_SUMMARY


def dashboard_payload() -> dict[str, Any]:
    episodes = yaml.safe_load(EPISODES_YAML.read_text(encoding="utf-8"))
    tour = yaml.safe_load(BEGINNER_TOUR_YAML.read_text(encoding="utf-8"))
    sample_eval = run_eval_on_file(SAMPLE_SUMMARY) if SAMPLE_SUMMARY.is_file() else None
    return {
        "title": "ニューススクレイピングと技術を実際に活かすアプリ",
        "tour": tour,
        "episodes": episodes.get("episodes"),
        "corpus": build_corpus_view(),
        "author_brief_count": len(load_briefs()),
        "author_brief_preview": load_briefs(limit=3),
        "query_library_count": len(load_queries()),
        "query_preview": load_queries(limit=3),
        "latest_collect": load_latest_collect(),
        "bench_demo": demo_view(),
        "sample_eval": sample_eval,
    }


HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8"/>
  <title>news-scrape-tech-apply</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --card: #fff;
      --line: #d8dce3;
      --accent: #0969da;
      --fail: #cf222e;
      --pass: #1a7f37;
    }
    body { font-family: system-ui, "Hiragino Sans", sans-serif; margin: 0; background: var(--bg); color: #1f2328; }
    header { background: #24292f; color: #fff; padding: 1.25rem 1.5rem; }
    header h1 { margin: 0 0 .35rem; font-size: 1.25rem; }
    header p { margin: 0; opacity: .88; font-size: .95rem; }
  nav { display: flex; gap: .5rem; flex-wrap: wrap; padding: .75rem 1.5rem; background: #fff; border-bottom: 1px solid var(--line); }
    nav button {
      border: 1px solid var(--line); background: #fff; border-radius: 999px; padding: .4rem .85rem;
      cursor: pointer; font-size: .9rem;
    }
    nav button.active { background: var(--accent); color: #fff; border-color: var(--accent); }
    main { max-width: 980px; margin: 0 auto; padding: 1.25rem 1.5rem 2.5rem; }
    section.panel { display: none; }
    section.panel.active { display: block; }
    .card {
      background: var(--card); border: 1px solid var(--line); border-radius: 10px;
      padding: 1rem 1.1rem; margin: .75rem 0; box-shadow: 0 1px 2px rgba(0,0,0,.04);
    }
    .ep-grid { display: grid; gap: .75rem; }
    @media (min-width: 720px) { .ep-grid { grid-template-columns: 1fr 1fr; } }
    .ep { border-left: 4px solid var(--accent); }
    .ep h3 { margin: 0 0 .35rem; font-size: 1.05rem; }
    .ep .mods { font-size: .82rem; color: #656d76; margin: .25rem 0 .5rem; }
    code, pre { font-family: ui-monospace, monospace; font-size: .85rem; }
    pre { background: #f6f8fa; border: 1px solid var(--line); border-radius: 8px; padding: .75rem; overflow: auto; }
    .corpus-card { border-left: 4px solid #8250df; }
    .verdict-fail { color: var(--fail); font-weight: 700; }
    .verdict-pass { color: var(--pass); font-weight: 700; }
    .flow { line-height: 1.55; }
    ul.compact { margin: .4rem 0; padding-left: 1.2rem; }
    a { color: var(--accent); }
  </style>
</head>
<body>
  <header>
    <h1 id="title">読み込み中…</h1>
    <p id="tagline"></p>
  </header>
  <nav id="tabs" aria-label="表示切替">
    <button type="button" data-tab="tour" class="active">① わかる？（中学生向け）</button>
    <button type="button" data-tab="corpus">② 第1回・5本コーパス</button>
    <button type="button" data-tab="loop">③ 第2回・メモと検索</button>
    <button type="button" data-tab="eval">④ 第3回・Evalデモ</button>
    <button type="button" data-tab="bench">⑤ 第4回・数字のラベル</button>
    <button type="button" data-tab="cli">⑥ コマンド一覧</button>
  </nav>
  <main>
    <section id="panel-tour" class="panel active"></section>
    <section id="panel-corpus" class="panel"></section>
    <section id="panel-loop" class="panel"></section>
    <section id="panel-eval" class="panel"></section>
    <section id="panel-bench" class="panel"></section>
    <section id="panel-cli" class="panel"></section>
  </main>
  <script>
    const esc = (s) => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    fetch('/api/dashboard').then(r => r.json()).then(d => {
      document.getElementById('title').textContent = d.title;
      document.getElementById('tagline').textContent = d.tour?.tagline ?? '';

      const tourEp = d.tour?.episodes ?? [];
      const metaEp = d.episodes ?? [];
      const byNum = Object.fromEntries(metaEp.map(e => [e.number, e]));

      let tourHtml = `<p class="card flow"><strong>${esc(d.tour?.metaphor?.title)}</strong><ul class="compact">` +
        (d.tour?.metaphor?.steps ?? []).map(s => `<li>${esc(s)}</li>`).join('') + '</ul></p>';
      tourHtml += '<div class="ep-grid">';
      tourEp.forEach(te => {
        const me = byNum[te.number] || {};
        tourHtml += `<article class="card ep">
          <h3>${te.emoji || ''} 第${te.number}回 — ${esc(me.title || te.one_line)}</h3>
          <p>${esc(te.one_line)}</p>
          <p class="mods">モジュール: <code>${(te.modules||[]).join('</code>, <code>')}</code></p>
          <p>${esc(te.detail).replace(/\\n/g, '<br/>')}</p>
          <p>試す: <code>${esc(te.try_cli)}</code></p>
        </article>`;
      });
      tourHtml += '</div>';
      tourHtml += `<p class="card flow"><strong>一周の流れ</strong><br/>
        RSS・5本シード → 著者メモ・検索ノート → Eval（赤ペン） → ベンチのラベル読み → Skillキット</p>`;
      document.getElementById('panel-tour').innerHTML = tourHtml;

      let corpHtml = '<p>第1回: 5本を<strong>別カード</strong>に並べる（1本にまとめない）。</p>';
      (d.corpus?.cards ?? []).forEach(c => {
        corpHtml += `<article class="card corpus-card">
          <strong>${esc(c.id)}</strong> ${esc(c.theme)} — 深掘りは第${c.deep_dive_episode}回<br/>
          <a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.title)}</a><br/>
          <small>${esc(c.conflation_warning)}</small>
        </article>`;
      });
      const col = d.latest_collect;
      if (col) {
        corpHtml += `<h3>直近の RSS 収集（${esc(col.date)}・${col.total}件）</h3>`;
        corpHtml += `<p><code>${esc(col.path)}</code></p>`;
        corpHtml += '<ul class="compact">';
        (col.preview || []).forEach(it => {
          const hint = (it.series_match_hint || []).join(', ') || '（ヒントなし）';
          corpHtml += `<li><a href="${esc(it.url)}">${esc(it.title)}</a> — match: ${esc(hint)}</li>`;
        });
        corpHtml += '</ul>';
        if ((col.errors||[]).length) corpHtml += `<pre>${esc(JSON.stringify(col.errors, null, 2))}</pre>`;
      } else {
        corpHtml += '<p class="card">まだ収集がありません。ターミナルで <code>news-tech collect --date $(date +%Y-%m-%d)</code> を実行してください。</p>';
      }
      document.getElementById('panel-corpus').innerHTML = corpHtml;

      let loopHtml = `<p>第2回: <code>data/author/brief.ndjson</code>（あなたの考え）と <code>data/library/queries.ndjson</code>（検索の成功例）。</p>
        <p>著者ブリーフ: <strong>${d.author_brief_count}</strong> 件 / クエリライブラリ: <strong>${d.query_library_count}</strong> 件</p>`;
      loopHtml += '<h3>直近の著者メモ</h3><pre>' + esc(JSON.stringify(d.author_brief_preview, null, 2)) + '</pre>';
      loopHtml += '<h3>直近の検索</h3><pre>' + esc(JSON.stringify(d.query_preview, null, 2)) + '</pre>';
      loopHtml += '<p>改善案: <code>news-tech improve</code> → <code>out/improvements-YYYY-MM-DD.md</code></p>';
      document.getElementById('panel-loop').innerHTML = loopHtml;

      const ev = d.sample_eval;
      let evHtml = '<p>第3回: stimuli（例文）を graders（ルール）で採点。<code>samples/sample-summary.md</code> は意図的に1つ FAIL します。</p>';
      if (ev) {
        const cls = ev.verdict === 'PASS' ? 'verdict-pass' : 'verdict-fail';
        evHtml += `<p class="card">総合: <span class="${cls}">${esc(ev.verdict)}</span></p><ul class="compact">`;
        (ev.graders||[]).forEach(g => {
          const gc = g.verdict === 'PASS' ? 'verdict-pass' : 'verdict-fail';
          evHtml += `<li><span class="${gc}">${esc(g.verdict)}</span> ${esc(g.id)} — ${esc(g.name)}`;
          if (g.hint) evHtml += ` <em>（${esc(g.hint)}）</em>`;
          evHtml += '</li>';
        });
        evHtml += '</ul><pre>' + esc(JSON.stringify(ev, null, 2)) + '</pre>';
      }
      document.getElementById('panel-eval').innerHTML = evHtml;

      const b = d.bench_demo;
      let benchHtml = '<p>第4回: 数値を<strong>再計算しない</strong>。種類ラベルだけ付ける。</p><ul class="compact">';
      (b.reading_guide||[]).forEach(line => { benchHtml += `<li>${esc(line)}</li>`; });
      benchHtml += '</ul><pre>' + esc(JSON.stringify(b, null, 2)) + '</pre>';
      document.getElementById('panel-bench').innerHTML = benchHtml;

      const cliRows = (d.tour?.episodes ?? []).map(te => [te.try_cli, `第${te.number}回`]);
      cliRows.push(['news-tech collect --date YYYY-MM-DD', '第1回 RSS']);
      cliRows.push(['news-tech improve', '第2回 改善メモ']);
      cliRows.push(['news-tech kit scaffold --slug NAME', '第5回 キット']);
      cliRows.push(['news-tech serve --port 8780', 'この画面']);
      let cliHtml = '<p>仮想環境を有効にしてから実行: <code>source .venv/bin/activate</code></p><table class="card" style="width:100%"><tr><th>コマンド</th><th>回</th></tr>';
      cliRows.forEach(([cmd, ep]) => {
        cliHtml += `<tr><td><code>${esc(cmd)}</code></td><td>${esc(ep)}</td></tr>`;
      });
      cliHtml += '</table>';
      document.getElementById('panel-cli').innerHTML = cliHtml;
    });

    document.getElementById('tabs').addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-tab]');
      if (!btn) return;
      const tab = btn.getAttribute('data-tab');
      document.querySelectorAll('nav button').forEach(b => b.classList.toggle('active', b === btn));
      document.querySelectorAll('section.panel').forEach(p => {
        p.classList.toggle('active', p.id === 'panel-' + tab);
      });
    });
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