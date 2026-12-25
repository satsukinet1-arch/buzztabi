#!/usr/bin/env python3
"""県別ガイドの静的ページ（検索エンジン向け）を作る。

使い方: python3 tools/build_pages.py /tmp/data.json
  data.json は index.html の GUIDE / REELS を書き出したもの（tools/export_data.py で作成）。
  旅ガイドがある県だけ /<slug>/index.html を作り、sitemap.xml とトップのリンク一覧を更新する。
"""
import json, re, sys, html, datetime, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://buzz-tabi.com'
IDX = (ROOT / 'index.html').read_text(encoding='utf-8')
CFG = (ROOT / 'config.js').read_text(encoding='utf-8')
RT_SLUG = dict(re.findall(r"'([^']+)':'([a-z]+)'", re.search(r'const RT_SLUG = \{(.*?)\};', IDX).group(1)))
RK_ID = re.search(r"affiliateId:\s*'([^']*)'", CFG).group(1)
A8_JALAN = (re.search(r"jalan:\s*'([^']*)'", CFG) or [None, ''])[1]
ORDER = ['北海道','青森','岩手','宮城','秋田','山形','福島','茨城','栃木','群馬','埼玉','千葉','東京','神奈川','新潟','富山','石川','福井','山梨','長野','岐阜','静岡','愛知','三重','滋賀','京都','大阪','兵庫','奈良','和歌山','鳥取','島根','岡山','広島','山口','徳島','香川','愛媛','高知','福岡','佐賀','長崎','熊本','大分','宮崎','鹿児島','沖縄']
CATN = {'view': 'デートスポット・絶景', 'food': 'ふたりのグルメ', 'stay': '記念日の宿・温泉', 'cafe': 'カフェ・夜景'}
e = lambda s: html.escape(str(s), quote=True)
full = lambda p: '北海道' if p == '北海道' else '東京都' if p == '東京' else p + '府' if p in ('京都', '大阪') else p + '県'


def rakuten(p):
    u = f'https://travel.rakuten.co.jp/yado/{RT_SLUG[p]}/'
    return f'https://hb.afl.rakuten.co.jp/hgc/{RK_ID}/?pc={urllib.parse.quote(u, safe="")}&m={urllib.parse.quote(u, safe="")}' if RK_ID else u


def jalan(p):
    u = f'https://www.jalan.net/{(ORDER.index(p) + 1) * 10000:06d}/'
    return f'https://px.a8.net/svt/ejp?a8mat={A8_JALAN}&a8ejpredirect={urllib.parse.quote(u, safe="")}' if A8_JALAN else u


CSS = """:root{color-scheme:light dark;--bg:light-dark(#fbfaf5,#0f1c1f);--card:light-dark(#fff,#16282b);--ink:light-dark(#14262a,#eef3f1);--sub:light-dark(#566a6d,#a9bbb9);--line:light-dark(#dfe5e2,#2a3d40);--brand:light-dark(#0e6b78,#3fb3c1);--soft:light-dark(#e3f0f1,#1b3337)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.85 "Hiragino Sans","Noto Sans JP",system-ui,sans-serif}
.pr{margin:0;padding:4px 12px;font-size:11px;color:var(--sub);text-align:center;border-bottom:1px solid var(--line)}
header{max-width:860px;margin:0 auto;padding:14px max(4vw,16px);display:flex;justify-content:space-between;align-items:center}
.logo{font-weight:900;font-size:22px;color:var(--ink);text-decoration:none}main{max-width:860px;margin:0 auto;padding:0 max(4vw,16px) 60px}
nav.bc{font-size:13px;color:var(--sub)}nav.bc a{color:var(--sub)}h1{font-size:clamp(25px,5vw,34px);line-height:1.3;margin:6px 0 12px}
h2{font-size:20px;margin:34px 0 10px;padding-top:16px;border-top:1px solid var(--line)}h3{font-size:16px;margin:16px 0 4px}
.lead{background:var(--soft);border-radius:18px;padding:16px 18px;font-weight:700}.glance{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin-top:10px}
.glance div{background:var(--card);border-radius:12px;padding:8px 12px;font-weight:700}.glance small{display:block;color:var(--sub);font-weight:400;font-size:12px}
ol.spots,ul.list{padding-left:1.3em}ol.spots li,ul.list li{margin:6px 0}b.n{display:block}
.cta{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.cta a{flex:1 1 220px;text-align:center;padding:12px 14px;border-radius:999px;font-weight:700;text-decoration:none;background:var(--brand);color:#fff}
.cta a.sub{background:var(--card);color:var(--brand);border:1px solid var(--line)}
.reel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:8px 0}.reel small{color:var(--sub)}
table.cal{width:100%;border-collapse:collapse;font-size:14px}table.cal th,table.cal td{border-bottom:1px solid var(--line);padding:6px;text-align:left;vertical-align:top}table.cal th{width:4em;color:var(--sub)}
.day{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px;margin:8px 0}.note{font-size:14px;color:var(--sub)}
footer{max-width:860px;margin:0 auto;padding:20px max(4vw,16px) 40px;font-size:13px;color:var(--sub);border-top:1px solid var(--line)}footer a{color:var(--sub)}
.others a{display:inline-block;margin:4px 6px 4px 0;padding:4px 12px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--ink);font-size:14px}"""


def page(p, g, reels, prefs):
    fp, slug = full(p), RT_SLUG[p]
    url = f'{SITE}/{slug}/'
    title = f'{fp}のカップル旅行・デートガイド｜バズったリールとモデルコース｜バズたび'
    desc = f'{fp}のふたり旅ガイド。{g["catch"]}。定番デートスポット、モデルコース、ご当地グルメ、泊まるエリア、月ごとの見どころ、Instagramで話題のリール{len(reels)}本をまとめました。'
    gl = g['glance']
    li = lambda arr: ''.join(f'<li><b class="n">{e(a)}</b>{e(b)}</li>' for a, b in arr)
    reel_html = ''
    for cat in ['view', 'food', 'cafe', 'stay']:
        rs = [r for r in reels if r['cat'] == cat]
        if not rs: continue
        reel_html += f'<h3>{CATN[cat]}</h3>' + ''.join(
            f'<div class="reel"><b>{e(r["spot"])}</b><br>{e(r.get("note", ""))}<br><small>投稿：@{e(r.get("account", ""))}</small> ・ <a href="{e(r["url"])}" rel="noopener" target="_blank">Instagramでリールを見る</a></div>' for r in rs)
    course = g['course']
    days = ''.join(f'<div class="day"><b>{i + 1}日目</b><ol>' + ''.join(f'<li>{e(s)}</li>' for s in d) + '</ol></div>' for i, d in enumerate(course['days']))
    cal = ''.join(f'<tr><th>{m}月</th><td>{"、".join(e(x) for x in g["season"][str(m)])}</td></tr>' for m in range(1, 13))
    app = f'/#p={urllib.parse.quote(p)}'
    plan = app + '/plan'
    others = ''.join(f'<a href="/{RT_SLUG[q]}/">{e(full(q))}</a>' for q in prefs if q != p)
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "バズたび", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": f'{fp}のカップル旅行・デート', "item": url}]},
        {"@context": "https://schema.org", "@type": "TouristDestination", "name": fp, "description": g['catch'], "url": url,
         "touristType": "カップル", "includesAttraction": [{"@type": "TouristAttraction", "name": a} for a, _ in g['date']]},
    ]
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:site_name" content="バズたび">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body>
<p class="pr">#アフィリエイト広告　このページには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a href="{app}" style="font-weight:700">リールで見る</a></header>
<main>
<nav class="bc"><a href="/">トップ</a> ＞ {e(fp)}のカップル旅行・デート</nav>
<h1>{e(fp)}のカップル旅行・デートガイド</h1>
<div class="lead">{e(g["catch"])}
<div class="glance"><div><small>ベストシーズン</small>{e(gl["best"])}</div><div><small>おすすめ日数</small>{e(gl["days"])}</div><div><small>こんなふたりに</small>{e(gl["who"])}</div></div></div>
<div class="cta"><a href="{plan}">このエリアで旅行プランを作る（無料）</a><a class="sub" href="{e(rakuten(p))}" rel="sponsored noopener">楽天トラベルで{e(fp)}の宿を見る</a></div>

<h2>{e(fp)}の定番デートスポット</h2><ol class="spots">{li(g["date"])}</ol>

<h2>Instagramで話題の{e(fp)}のリール</h2>
<p class="note">実際に投稿されて人気になったリールを、ジャンル別に集めました。投稿者の方の作品はInstagramでご覧ください。</p>
{reel_html or '<p>準備中です。</p>'}

<h2>モデルコース：{e(course["name"])}</h2>{days}<p class="note">{e(course.get("note", ""))}</p>
<div class="cta"><a href="{plan}">出発地と日数に合わせてプランを作る</a></div>

<h2>{e(fp)}で食べたいご当地グルメ</h2><ul class="list">{li(g["food"])}</ul>

<h2>泊まるならこのエリア</h2><ul class="list">{li(g["stay"])}</ul>
<div class="cta"><a href="{e(rakuten(p))}" rel="sponsored noopener">楽天トラベルで宿をさがす</a><a class="sub" href="{e(jalan(p))}" rel="sponsored noopener">じゃらんで宿をさがす</a></div>

<h2>行き方・基本情報</h2><ul class="list">{li(g["basics"])}</ul>
<h2>月ごとの見どころ</h2><table class="cal">{cal}</table>
<h2>失敗しないコツ</h2><ul class="list">{li(g["tips"])}</ul>
<h2>雨の日のデート</h2><ul class="list">{li(g["rainy"])}</ul>
<h2>車で回るなら</h2><ul class="list">{li(g["car"])}</ul>
<h2>公式の情報</h2><ul class="list">{"".join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{e(n)}</a> — {e(d)}</li>' for n, u, d in g["links"])}</ul>
<p class="note">所要時間や見頃は目安です。営業時間・料金・イベントの開催は、おでかけ前に公式サイトでご確認ください。</p>

<h2>ほかの旅先</h2><div class="others">{others}</div>
</main>
<footer><a href="/">バズたび トップ</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer>
</body></html>
'''


def main():
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    G, R = d['GUIDE'], d['REELS']
    prefs = [p for p in ORDER if p in G]
    for p in prefs:
        out = ROOT / RT_SLUG[p] / 'index.html'
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(p, G[p], [r for r in R if r['pref'] == p], prefs), encoding='utf-8')
        print('wrote', out.relative_to(ROOT))
    today = datetime.date.today().isoformat()
    urls = [(SITE + '/', 'weekly', '1.0')] + [(f'{SITE}/{RT_SLUG[p]}/', 'weekly', '0.8') for p in prefs] + [(SITE + '/about.html', 'yearly', '0.3'), (SITE + '/privacy.html', 'yearly', '0.3')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n' for u, c, pr in urls) + '</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    # トップの「県別ガイド」リンク一覧（クローラーが見つけられるよう、普通のリンクで置く）
    links = '<!--GUIDES-->' + ''.join(f'<a href="/{RT_SLUG[p]}/">{e(full(p))}</a>' for p in prefs) + '<!--/GUIDES-->'
    idx = re.sub(r'<!--GUIDES-->.*?<!--/GUIDES-->', links, IDX, flags=re.S)
    (ROOT / 'index.html').write_text(idx, encoding='utf-8')


if __name__ == '__main__':
    main()
