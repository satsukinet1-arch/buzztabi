#!/usr/bin/env python3
"""トップページ index.html を tools/index_template.html から作る。
使い方: python3 tools/build_index.py
  - 県リンク（<!--GUIDES-->）は今の index.html から引き継ぐ（build_pages.py が更新）
  - SEASONAL / CAPITAL / RT_SLUG は tools/consts.js"""
import pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
t = (R / 'tools/index_template.html').read_text(encoding='utf-8')
cur = (R / 'index.html').read_text(encoding='utf-8') if (R / 'index.html').exists() else ''
m = re.search(r'<!--GUIDES-->.*?<!--/GUIDES-->', cur, re.S)
logo = '<a class="logo" href="/" aria-label="バズたび トップへ">バズたび<svg viewBox="0 0 16 22" aria-hidden="true" style="width:14px;height:20px"><path style="fill:var(--brand)" d="M8 0C3.6 0 0 3.5 0 7.8 0 13.5 8 22 8 22s8-8.5 8-14.2C16 3.5 12.4 0 8 0z"/><circle cx="8" cy="8" r="3" fill="#fff"/></svg></a>'
out = t.replace('%%LOGO%%', logo).replace('%%GUIDES%%', m.group(0) if m else '<!--GUIDES--><!--/GUIDES-->').replace('%%CONSTS%%', (R / 'tools/consts.js').read_text(encoding='utf-8').strip())
(R / 'index.html').write_text(out, encoding='utf-8'); print('wrote index.html', len(out))
