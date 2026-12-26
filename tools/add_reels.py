"""リールを REELS に追加する。使い方: python3 tools/add_reels.py reels.json
reels.json = [{pref, cat, spot, note, id, account, geo?, spots?, walk?}]（geo はスポットの位置、spots はまとめリールの登場スポット）"""
import json, sys
p = 'data/reels.js'; s = open(p, encoding='utf-8').read()
new = json.load(open(sys.argv[1], encoding='utf-8'))
i = s.index('const REELS = ['); j = s.index('\n];', i)
lines, geo = [], {}
for r in new:
    url = f"https://www.instagram.com/reel/{r['id']}/"
    if url in s[i:j]: print('skip', r['id']); continue
    o = {k: r[k] for k in ('pref', 'cat', 'spot', 'note')}
    o['url'] = url; o['account'] = r['account']
    for k in ('walk', 'spots', 'list', 'stay', 'ski'):
        if k in r: o[k] = r[k]
    lines.append('  ' + json.dumps(o, ensure_ascii=False))
    if 'geo' in r: geo[r['spot']] = r['geo']
s = s[:j] + ',\n' + ',\n'.join(lines) + s[j:]
geo = {k: v for k, v in geo.items() if f"\n  '{k}': [" not in s}
if geo:
    s = s.replace('const GEO = {', 'const GEO = {\n  ' + ',\n  '.join(f"'{k}': [{v[0]:.4f}, {v[1]:.4f}]" for k, v in geo.items()) + ',', 1)
open(p, 'w', encoding='utf-8').write(s)
print('added', len(lines), 'geo', len(geo))
