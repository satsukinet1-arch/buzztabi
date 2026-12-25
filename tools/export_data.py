#!/usr/bin/env python3
"""index.html の GUIDE / REELS と、県ごとのアクセス目安・自動プラン例を JSON に書き出す（build_pages.py 用）。要 playwright。
使い方: python3 tools/export_data.py /tmp/data.json"""
import sys, pathlib, datetime
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'index.html').read_text(encoding='utf-8').replace("const sc = document.createElement('script');", "window.__X={GUIDE,REELS,moves,buildPlans,hh,yen,STYLES};const sc = document.createElement('script');", 1)
tmp = root / '_export_tmp.html'; tmp.write_text(s, encoding='utf-8')
start = (datetime.date.today() + datetime.timedelta(days=30)).isoformat()
JS = """(start) => {
  const X = window.__X, out = {GUIDE: X.GUIDE, REELS: X.REELS, access: {}, plans: {}, planStart: start};
  const ORG = ['東京', '大阪', '愛知', '福岡'];
  for (const p of Object.keys(X.GUIDE)) {
    out.access[p] = ORG.filter(o => o !== p).map(o => ({from: o, modes: X.moves(o, p, 2).map(m => ({mode: m.mode, label: m.label, h: X.hh(m.h), cost: X.yen(m.cost * 2)}))}));
    const from = p === '東京' ? '大阪' : '東京';
    out.plans[p] = X.buildPlans({from, to: p, party: 2, mode: 'auto', nights: 'auto', start, want: []}).map(x => ({
      style: x.st.name, note: x.st.note, nights: x.n, move: x.mv.label + '・片道約' + X.hh(x.mv.h), stay: x.stayArea, per: X.yen(x.per), from,
      days: x.days.map(d => d.stops.map(s => s.t ? (s.t + ' ' + s.label) : (s.label || s.name || '')))}));
  }
  return JSON.stringify(out);
}"""
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page()
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(800)
        pathlib.Path(sys.argv[1]).write_text(pg.evaluate(JS, start), encoding='utf-8'); b.close()
finally:
    tmp.unlink()
