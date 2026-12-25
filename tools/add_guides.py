"""ガイドJSと位置情報をindex.htmlに追加する。使い方: python3 tools/add_guides.py guides.js extra.json
extra.json = {"geo": {名前: [lat,lng]}, "gate": {県: [lat,lng]}, "isles": [[名前, 正規表現]], "seasonal": [[正規表現, [月...]]]}"""
import json, sys, re
js, extra = open(sys.argv[1], encoding='utf-8').read().rstrip(), json.load(open(sys.argv[2], encoding='utf-8'))
p = 'index.html'; s = open(p, encoding='utf-8').read()
i = s.index('const GUIDE = {'); j = s.index('\n};', i)
names = re.findall(r"^  '([^']+)': \{", js, re.M)
for n in names:
    assert f"\n  '{n}': {{" not in s[i:j], f'already: {n}'
s = s[:j] + ',\n' + js + s[j:]
geo = {k: v for k, v in extra.get('geo', {}).items() if f"\n  '{k}': [" not in s}
if geo:
    s = s.replace('const GEO = {', 'const GEO = {\n  ' + ',\n  '.join(f"'{k}': [{v[0]:.4f}, {v[1]:.4f}]" for k, v in geo.items()) + ',', 1)
for k, v in extra.get('gate', {}).items():
    s = s.replace('const GATE = {', f"const GATE = {{'{k}': [{v[0]:.4f}, {v[1]:.4f}], ", 1)
for n, r in extra.get('isles', []):
    s = s.replace('const ISLES = [', f"const ISLES = [['{n}', /{r}/], ", 1)
for r, m in extra.get('seasonal', []):
    s = s.replace('const SEASONAL = [', f"const SEASONAL = [[/{r}/, {json.dumps(m)}], ", 1)
open(p, 'w', encoding='utf-8').write(s)
print('added', names, 'geo', len(geo))
