#!/usr/bin/env python3
"""index.html の GUIDE / REELS を JSON に書き出す（build_pages.py 用）。要 playwright。
使い方: python3 tools/export_data.py /tmp/data.json"""
import sys, pathlib, tempfile
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'index.html').read_text(encoding='utf-8').replace("const sc = document.createElement('script');", "window.__D={GUIDE,REELS};const sc = document.createElement('script');", 1)
tmp = root / '_export_tmp.html'; tmp.write_text(s, encoding='utf-8')
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page()
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(800)
        pathlib.Path(sys.argv[1]).write_text(pg.evaluate('JSON.stringify(window.__D)'), encoding='utf-8'); b.close()
finally:
    tmp.unlink()
