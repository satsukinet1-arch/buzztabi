"""ガイドJSと位置情報を data/ に追加する。使い方: python3 tools/add_guides.py guides.js extra.json
extra.json = {"geo": {名前: [lat,lng]}, "seasonal": [[正規表現, [月...]]]}
追加後は python3 tools/build_index.py と、静的ページの作り直し（export_data → build_pages）を行う。"""
import json, sys, re
js, extra = open(sys.argv[1], encoding='utf-8').read().rstrip(), json.load(open(sys.argv[2], encoding='utf-8'))
gp = 'data/guide.js'; g = open(gp, encoding='utf-8').read()
i = g.index('const GUIDE = {'); j = g.index('\n};', i)
names = re.findall(r"^  '([^']+)': \{", js, re.M)
for n in names:
    assert f"\n  '{n}': {{" not in g[i:j], f'already: {n}'
open(gp, 'w', encoding='utf-8').write(g[:j] + ',\n' + js + g[j:])
rp = 'data/reels.js'; s = open(rp, encoding='utf-8').read()
geo = {k: v for k, v in extra.get('geo', {}).items() if f"\n  '{k}': [" not in s}
if geo:
    s = s.replace('const GEO = {', 'const GEO = {\n  ' + ',\n  '.join(f"'{k}': [{v[0]:.4f}, {v[1]:.4f}]" for k, v in geo.items()) + ',', 1)
open(rp, 'w', encoding='utf-8').write(s)
cp = 'tools/consts.js'; c = open(cp, encoding='utf-8').read()
for r, m in extra.get('seasonal', []):
    c = c.replace('const SEASONAL = [', f"const SEASONAL = [[/{r}/, {json.dumps(m)}], ", 1)
open(cp, 'w', encoding='utf-8').write(c)
print('added', names, 'geo', len(geo))
