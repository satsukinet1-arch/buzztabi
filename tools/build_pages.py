#!/usr/bin/env python3
"""県別ガイドの静的ページ（検索エンジン向け）を作る。

使い方: python3 tools/build_pages.py /tmp/data.json
  data.json は index.html の GUIDE / REELS を書き出したもの（tools/export_data.py で作成）。
  旅ガイドがある県だけ /<slug>/index.html を作り、sitemap.xml とトップのリンク一覧を更新する。
"""
import json, re, sys, html, datetime, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://buzz-tabi.com'
CFG = (ROOT / 'config.js').read_text(encoding='utf-8')
RT_SLUG = dict(re.findall(r"'([^']+)':'([a-z]+)'", re.search(r'const RT_SLUG = \{(.*?)\};', (ROOT / 'tools/consts.js').read_text(encoding='utf-8')).group(1)))
RK_ID = re.search(r"affiliateId:\s*'([^']*)'", CFG).group(1)
A8_JALAN = (re.search(r"jalan:\s*'([^']*)'", CFG) or [None, ''])[1]
ORDER = ['北海道','青森','岩手','宮城','秋田','山形','福島','茨城','栃木','群馬','埼玉','千葉','東京','神奈川','新潟','富山','石川','福井','山梨','長野','岐阜','静岡','愛知','三重','滋賀','京都','大阪','兵庫','奈良','和歌山','鳥取','島根','岡山','広島','山口','徳島','香川','愛媛','高知','福岡','佐賀','長崎','熊本','大分','宮崎','鹿児島','沖縄']
REGIONS = [('北海道・東北', ORDER[0:7]), ('関東', ORDER[7:14]), ('中部', ORDER[14:23]), ('近畿', ORDER[23:30]), ('中国・四国', ORDER[30:39]), ('九州・沖縄', ORDER[39:47])]
region_of = lambda p: next(r for r, ps in REGIONS if p in ps)
ORGN = {'東京': '東京', '大阪': '大阪', '愛知': '名古屋', '福岡': '福岡'}
CATN = {'view': 'デートスポット・絶景', 'food': 'ふたりのグルメ', 'stay': '記念日の宿・温泉', 'cafe': 'カフェ・夜景'}
e = lambda s: html.escape(str(s), quote=True)
full = lambda p: '北海道' if p == '北海道' else '東京都' if p == '東京' else p + '府' if p in ('京都', '大阪') else p + '県'


def rakuten(p):
    u = f'https://travel.rakuten.co.jp/yado/{RT_SLUG[p]}/'
    return f'https://hb.afl.rakuten.co.jp/hgc/{RK_ID}/?pc={urllib.parse.quote(u, safe="")}&m={urllib.parse.quote(u, safe="")}' if RK_ID else u


def jalan(p):
    u = f'https://www.jalan.net/{(ORDER.index(p) + 1) * 10000:06d}/'
    return f'https://px.a8.net/svt/ejp?a8mat={A8_JALAN}&a8ejpredirect={urllib.parse.quote(u, safe="")}' if A8_JALAN else u


CSS = """:root{color-scheme:light dark;--bg:light-dark(#faf7f2,#0f1c1f);--card:light-dark(#fff,#16282b);--ink:light-dark(#2b3436,#eef3f1);--sub:light-dark(#5e6b6d,#a9bbb9);--line:light-dark(#e7e1d8,#2a3d40);--brand:light-dark(#2b767d,#3fb3c1);--soft:light-dark(#e6f2f2,#1b3337)}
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
.toc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:18px 0}.toc ol{margin:6px 0 0;padding-left:1.4em;columns:2;font-size:14px}.toc a,main a:not([class]){color:var(--brand)}
.tw{overflow-x:auto}table.acc{width:100%;border-collapse:collapse;font-size:14px;min-width:460px}table.acc th,table.acc td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left}
.pcs{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px}.pc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}.pc small{display:block;color:var(--sub)}.pc dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:8px 0 0;font-size:14px}.pc dt{color:var(--sub)}.pc dd{margin:0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0}summary{font-weight:700;cursor:pointer}details p{margin:8px 0 0}
.others a{display:inline-block;margin:4px 6px 4px 0;padding:4px 12px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--ink);font-size:14px}
/* 2026-12 リノベーション */
body{font-family:"Hiragino Sans","Noto Sans JP",system-ui,sans-serif;padding-bottom:0}
header{max-width:1000px}.logo{display:flex;align-items:center;gap:4px}
header .hbtn{font-size:14px;font-weight:700;text-decoration:none;color:#fff;background:#c2502f;border-radius:999px;padding:8px 16px}
.phero{color:#fff;background:radial-gradient(60% 80% at 90% 0%,rgba(255,170,90,.35),transparent 60%),linear-gradient(160deg,#1d5960,#2b767d 60%,#34858b);padding:22px 0 26px}
.phero .in{max-width:1000px;margin:0 auto;padding:0 max(4vw,16px)}
.phero nav.bc,.phero nav.bc a{color:rgba(255,255,255,.75)}
.phero h1{color:#fff;font-size:clamp(26px,4.6vw,40px);margin:8px 0 10px}
.phero .catch{font-size:clamp(15px,2vw,17px);line-height:1.8;color:rgba(255,255,255,.9);margin:0 0 14px;max-width:40em;font-weight:700}
.phero .glance{margin-top:0}.phero .glance div{background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.18)}.phero .glance small{color:rgba(255,255,255,.7)}
.phero .cta a{background:#c2502f;font-size:16px;padding:14px}.phero .cta a.sub{background:#fff;color:#2b767d;border:0}
main{max-width:1000px}
h2{font-size:22px;border-top:0;padding-top:8px;margin-top:42px;display:flex;align-items:center;gap:10px}
h2::before{content:"";width:6px;height:1.1em;border-radius:3px;background:var(--brand);flex:none}
ol.spots{list-style:none;padding:0;counter-reset:s;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
ol.spots li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 14px 12px 50px;margin:0;position:relative;font-size:14px;color:var(--sub);line-height:1.6}
ol.spots li::before{content:counter(s);position:absolute;left:12px;top:12px;width:28px;height:28px;border-radius:50%;background:var(--brand);color:#fff;font-weight:900;display:grid;place-items:center;font-size:14px}
ol.spots li b.n{color:var(--ink);font-size:16px;margin-bottom:2px}
.reels{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;align-items:start}
.reel{border-radius:18px;padding:0;overflow:hidden;margin:0}.reel .rt{padding:12px 14px}
.reel blockquote.instagram-media{margin:0!important;min-width:0!important;width:100%!important;border:0!important;border-radius:0!important}
.reel .ig{display:block;background:linear-gradient(160deg,#2b767d,#1d5960);color:#fff;padding:40px 16px;text-align:center;font-weight:700;text-decoration:none}
.day{border-radius:16px}
.reel a.more{display:block;margin-top:8px;text-align:center;color:var(--brand);font-weight:700;font-size:14px}.reel a.near{display:block;margin-top:8px;text-align:center;background:#c2502f;color:#fff;font-weight:700;text-decoration:none;border-radius:999px;padding:10px}.toc{border-radius:16px}
.mbar{position:fixed;inset:auto 0 0 0;z-index:20;padding:10px max(4vw,16px) calc(10px + env(safe-area-inset-bottom));background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-top:1px solid var(--line);display:none}
.mbar a{display:block;text-align:center;background:#c2502f;color:#fff;font-weight:700;text-decoration:none;border-radius:999px;padding:13px}
@media(max-width:760px){.mbar{display:block}body{padding-bottom:76px}.toc ol{columns:1}header .hbtn{display:none}}"""


def page(p, g, reels, prefs):
    fp, slug = full(p), RT_SLUG[p]
    url = f'{SITE}/{slug}/'
    title = f'{fp}のカップル旅行・デートガイド｜' + ('バズったリールと近くの宿' if reels else '定番スポットと泊まるエリア') + '｜バズたび'
    desc = f'{fp}のふたり旅ガイド。{g["catch"]}。定番デートスポット、モデルコース、ご当地グルメ、泊まるエリア、月ごとの見どころ' + (f'、Instagramで話題のリール{len(reels)}本' if reels else '') + 'をまとめました。'
    gl = g['glance']
    li = lambda arr: ''.join(f'<li><b class="n">{e(a)}</b>{e(b)}</li>' for a, b in arr)
    reel_html = ''
    for cat in ['view', 'food', 'cafe', 'stay']:
        rs = [r for r in reels if r['cat'] == cat]
        if not rs: continue
        reel_html += f'<div class="reels">' + ''.join(
            f'<div class="reel"><blockquote class="instagram-media" data-instgrm-permalink="{e(r["url"])}" data-instgrm-version="14"><a class="ig" href="{e(r["url"])}" rel="noopener" target="_blank">▶ Instagramでリールを見る</a></blockquote><div class="rt"><b>{e(r["spot"])}</b><br>{e(r.get("note", ""))}{("<br><small>登場スポット：" + " ／ ".join(e(v["name"]) for v in r["spots"]) + "</small>") if r.get("spots") else ""}<br><small>宿：{e(r["stay"]["name"])} ・ 投稿：@{e(r.get("account", ""))}</small><a class="near" href="/#s={e(r["url"].rstrip("/").split("/")[-1])}">このリールの宿を予約する</a><a class="more" href="/stay/{e(rid(r))}/">{e(r["stay"]["name"])}の詳しいページ</a></div></div>' for r in rs) + '</div>'
    course = g['course']
    days = ''.join(f'<div class="day"><b>{i + 1}日目</b><ol>' + ''.join(f'<li>{e(s)}</li>' for s in d) + '</ol></div>' for i, d in enumerate(course['days']))
    cal = ''.join(f'<tr><th>{m}月</th><td>{"、".join(e(x) for x in g["season"][str(m)])}</td></tr>' for m in range(1, 13))
    app = f'/#p={urllib.parse.quote(p)}'
    near = [q for q in prefs if q != p and region_of(q) == region_of(p)]
    others = ''.join(f'<a href="/{RT_SLUG[q]}/">{e(full(q))}</a>' for q in near + [q for q in prefs if q != p and q not in near])
    faq = [
        (f'{fp}のカップル旅行は何泊がおすすめ？', f'{gl["days"]}が目安です。' + next((v for k, v in g['basics'] if k == 'おすすめ日数'), '')),
        (f'{fp}のベストシーズンはいつ？', f'{gl["best"]}がおすすめです。' + next((v for k, v in g['basics'] if k == 'ベストシーズン'), '')),
        (f'{fp}への行き方は？', '。'.join(v for k, v in g['basics'] if k in ('行き方',) or k.endswith('へ')) + '。'),
        (f'{fp}でカップルにおすすめのデートスポットは？', '、'.join(a for a, _ in g['date'][:4]) + 'などが定番です。'),
        (f'{fp}で泊まるならどのエリア？', '、'.join(f'{a}（{b}）' for a, b in g['stay'][:3]) + 'が選びやすいエリアです。'),
        (f'{fp}で雨の日のデートは？', '、'.join(f'{a}（{b}）' for a, b in g['rainy'][:3]) + 'など、屋内で楽しめる場所があります。'),
    ]
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    toc = [('spots', '定番デートスポット'), ('islands', '島めぐり'), ('reels', 'リールに出てくる宿'), ('course', 'モデルコース'), ('food', 'ご当地グルメ'), ('stay', '泊まるエリア'), ('season', '月ごとの見どころ'), ('tips', '失敗しないコツ'), ('faq', 'よくある質問')]
    if not reels: toc = [t for t in toc if t[0] != 'reels']
    if not g.get('islands'): toc = [t for t in toc if t[0] != 'islands']
    else: faq.append((f'{fp}でカップルにおすすめの島は？', '、'.join(f'{a}（{b}）' for a, b in g['islands'][:3]) + 'などがあります。'))
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    toc_html = '<nav class="toc"><b>このページの内容</b><ol>' + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + '</ol></nav>'
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "バズたび", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": "旅先ガイド", "item": SITE + '/guide/'},
            {"@type": "ListItem", "position": 3, "name": f'{fp}のカップル旅行・デート', "item": url}]},
        {"@context": "https://schema.org", "@type": "TouristDestination", "name": fp, "description": g['catch'], "url": url,
         "touristType": "カップル", "includesAttraction": [{"@type": "TouristAttraction", "name": a} for a, _ in g['date']]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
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
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールの宿をさがす</a></header>
<div class="phero"><div class="in">
<nav class="bc"><a href="/">トップ</a> ＞ <a href="/guide/">旅先ガイド</a> ＞ {e(region_of(p))} ＞ {e(fp)}</nav>
<h1>{e(fp)}のカップル旅行・デートガイド</h1>
<p class="catch">{e(g["catch"])}</p>
<div class="glance"><div><small>ベストシーズン</small>{e(gl["best"])}</div><div><small>おすすめ日数</small>{e(gl["days"])}</div><div><small>こんなふたりに</small>{e(gl["who"])}</div></div>
{f'<div class="cta"><a href="#reels">リールに出てくる{e(fp)}の宿を見る</a></div>' if reel_html else ''}
</div></div>
<main>

{toc_html}
<h2 id="spots">{e(fp)}の定番デートスポット</h2><ol class="spots">{li(g["date"])}</ol>

{f'<h2 id="islands">{e(fp)}の島めぐり</h2><p class="note">船や橋で渡れる島々。日帰りでも、島に泊まってゆっくり過ごすのもおすすめです。船の時刻は事前に確認してください。</p><ul class="list">' + li(g['islands']) + '</ul>' if g.get('islands') else ''}
{f'<h2 id="reels">リールに出てくる{e(fp)}の宿</h2><p class="note">泊まる宿がはっきり映っているリールだけを集めました。ボタンから、そのリールの宿の予約ページへ進めます。投稿者の方の作品はInstagramでご覧ください。</p>' + reel_html if reel_html else ''}

<h2 id="course">モデルコース：{e(course["name"])}</h2>{days}<p class="note">{e(course.get("note", ""))}</p>

<h2 id="food">{e(fp)}で食べたいご当地グルメ</h2><ul class="list">{li(g["food"])}</ul>

<h2 id="stay">泊まるならこのエリア</h2><ul class="list">{li(g["stay"])}</ul>

<h2>行き方・基本情報</h2><ul class="list">{li(g["basics"])}</ul>
<h2 id="season">月ごとの見どころ</h2><table class="cal">{cal}</table>
<h2 id="tips">失敗しないコツ</h2><ul class="list">{li(g["tips"])}</ul>
<h2>雨の日のデート</h2><ul class="list">{li(g["rainy"])}</ul>
<h2>車で回るなら</h2><ul class="list">{li(g["car"])}</ul>
<h2>公式の情報</h2><ul class="list">{"".join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{e(n)}</a> — {e(d)}</li>' for n, u, d in g["links"])}</ul>
<p class="note">所要時間や見頃は目安です。営業時間・料金・イベントの開催は、おでかけ前に公式サイトでご確認ください。</p>

<h2 id="faq">よくある質問</h2>{faq_html}

<h2>ほかの旅先</h2><div class="others">{others}</div>
</main>
<footer><a href="/">バズたび トップ</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer>
<div class="mbar"><a href="{app if reel_html else "/"}">{e(fp) + "のリールの宿を見る" if reel_html else "リールの宿をさがす"}</a></div>
{'<script async src="https://www.instagram.com/embed.js"></script>' if reel_html else ''}
</body></html>
'''


def hub(G, R, prefs):
    title = 'カップル旅行・デートの旅先ガイド一覧｜都道府県別のモデルコースと話題のリール｜バズたび'
    desc = 'ふたり旅の旅先を都道府県別にまとめたガイド一覧。各県の定番デートスポット、モデルコース、ご当地グルメ、泊まるエリア、Instagramで話題のリールを掲載しています。'
    body = ''
    for r, ps in REGIONS:
        have = [p for p in ps if p in G]
        if not have: continue
        body += f'<h2>{e(r)}</h2>' + ''.join(
            f'<a class="card" href="/{RT_SLUG[p]}/"><b>{e(full(p))}</b><span>{e(G[p]["catch"])}</span><small>ベスト：{e(G[p]["glance"]["best"])} ・ {e(G[p]["glance"]["days"])} {(" ・ リール" + str(sum(1 for x in R if x["pref"] == p and x.get("stay"))) + "本") if any(x["pref"] == p for x in R) else ""}</small></a>' for p in have)
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{SITE}/{RT_SLUG[p]}/', "name": f'{full(p)}のカップル旅行・デートガイド'} for i, p in enumerate(prefs)]}
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/guide/">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/guide/"><meta property="og:site_name" content="バズたび">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}
.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin:8px 0;text-decoration:none;color:var(--ink)}}.card b{{font-size:18px;display:block}}.card span{{display:block}}.card small{{color:var(--sub)}}</style></head><body>
<p class="pr">#アフィリエイト広告　このサイトには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a href="/" style="font-weight:700">リールで見る</a></header>
<main><nav class="bc"><a href="/">トップ</a> ＞ 旅先ガイド</nav>
<h1>カップル旅行・デートの旅先ガイド</h1>
<p class="lead">ふたり旅の行き先を、都道府県ごとにまとめています。定番デート、モデルコース、話題のリールと近くの宿まで、1ページで旅の準備ができます。ガイドは人気の旅先から順に増やしています。</p>
{body}
</main><footer><a href="/">バズたび トップ</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer></body></html>
'''


import math
PRI = {}
STATS = {}
def man(n):
    return f'約{n/10000:.1f}万'.replace('.0万', '万') if n >= 10000 else f'{n:,}'
def code(r): return r['url'].rstrip('/').split('/')[-1]
def rid(r): return PRI.get(r['stay']['name'], code(r)) if r.get('stay') else code(r)
def geo_of(r, GEO):
    if r['spot'] in GEO: return GEO[r['spot']]
    for v in r.get('spots') or []:
        if v.get('kind') == 'stay' and v.get('geo'): return v['geo']
    return None
def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371*2*math.asin(math.sqrt(h))
def rk_hotel(i):
    u = f'https://hotel.travel.rakuten.co.jp/hinfo/{i}/'
    return f'https://hb.afl.rakuten.co.jp/hgc/{RK_ID}/?pc={urllib.parse.quote(u, safe="")}&m={urllib.parse.quote(u, safe="")}' if RK_ID else u
def jl_hotel(i):
    u = f'https://www.jalan.net/yad{i}/'
    return f'https://px.a8.net/svt/ejp?a8mat={A8_JALAN}&a8ejpredirect={urllib.parse.quote(u, safe="")}' if A8_JALAN else u
MON = datetime.date.today().month

def stay_page(r, G, S, GEO):
    p, st, i = r['pref'], r['stay'], code(r)
    sib = [x for x in S if x is not r and x['stay']['name'] == r['stay']['name']]
    fp, name = full(p), r['stay']['name']
    g = G.get(p, {})
    url = f'{SITE}/stay/{rid(r)}/'
    title = f'{name}（{fp}）｜インスタで話題のリールと予約｜バズたび'
    desc = f'{fp}の「{name}」がInstagramのリールで話題。{r.get("note", "")}'[:118] + ' リールで雰囲気を確かめて、楽天トラベルなどの予約ページへそのまま進めます。'
    btn = []
    if st.get('rakuten'): btn.append(f'<a href="{e(rk_hotel(st["rakuten"]))}" rel="sponsored noopener" target="_blank">楽天トラベルで空室を見る</a>')
    if st.get('jalan'): btn.append(f'<a class="sub" href="{e(jl_hotel(st["jalan"]))}" rel="sponsored noopener" target="_blank">じゃらんで見る</a>')
    if st.get('url') and not st.get('rakuten'): btn.append(f'<a href="{e(st["url"])}" rel="noopener" target="_blank">公式サイトで予約する</a>')
    sites = '・'.join(x for x, k in (('楽天トラベル', 'rakuten'), ('じゃらん', 'jalan')) if st.get(k)) or '公式サイト'
    me = geo_of(r, GEO)
    near = []
    if me:
        near = sorted(((km(me, geo_of(x, GEO)), x) for x in S if x['stay']['name'] != name and geo_of(x, GEO)), key=lambda t: t[0])[:6]
    near_html = ''.join(f'<a class="nh" href="/stay/{rid(x)}/"><b>{e(x["stay"]["name"])}</b><small>{e(full(x["pref"]))} ・ 約{round(d):,}km</small></a>' for d, x in near)
    same = []
    for x in S:
        if x['pref'] == p and x['stay']['name'] != name and all(y['stay']['name'] != x['stay']['name'] for y in same): same.append(x)
    same_html = ''.join(f'<li><a href="/stay/{rid(x)}/">{e(x["stay"]["name"])}</a></li>' for x in same)
    dates = g.get('date', [])[:4]
    date_html = ''.join(f'<li><b class="n">{e(a)}</b>{e(b)}</li>' for a, b in dates)
    season_now = '、'.join(g.get('season', {}).get(str(MON), []))
    best = g.get('glance', {}).get('best', '')
    ski = r.get('ski')
    acc = next((v for k, v in g.get('basics', []) if k == '行き方'), '')
    faq = [(f'{name}はどこで予約できる？', f'{sites}で予約できます。このページのボタンから、{name}の予約ページへそのまま進めます。料金や空室は予約サイトで最新の情報をご確認ください。')]
    if near: faq.append((f'{name}の近くでほかに話題の宿は？', '、'.join(f'{x["stay"]["name"]}（約{round(d)}km）' for d, x in near[:3]) + 'などがあります。'))
    if best: faq.append((f'{fp}旅行のベストシーズンは？', f'{best}がおすすめです。' + (f'{MON}月は{season_now}が見どころです。' if season_now else '')))
    if ski: faq.append((f'{name}はスキー・スノーボードに便利？', 'スキー場に近い・ゲレンデに面した宿としてリールで紹介されています。冬（12月〜3月ごろ）のゲレンデの営業期間は公式サイトでご確認ください。'))
    pts = []
    for x in [r] + sib:
        for t in STATS.get(code(x), {}).get('points', []):
            if t not in pts: pts.append(t)
    points_html = f'<h2>リールと投稿から分かること</h2><ul class="list">' + ''.join(f'<li>{e(t)}</li>' for t in pts) + '</ul><p class="note">バズたび編集部がリールと投稿文を見てまとめた内容です（投稿時点）。最新の情報は宿の公式サイトでご確認ください。</p>' if pts else ''
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    lodg = {"@context": "https://schema.org", "@type": "LodgingBusiness", "name": name, "url": url, "description": r.get('note', ''), "address": {"@type": "PostalAddress", "addressRegion": fp, "addressCountry": "JP"}}
    if me: lodg["geo"] = {"@type": "GeoCoordinates", "latitude": me[0], "longitude": me[1]}
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "バズたび", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": f'{fp}のカップル旅行・デート', "item": f'{SITE}/{RT_SLUG[p]}/'},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
          lodg,
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:site_name" content="バズたび">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}
.nhs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}}.nh{{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px;text-decoration:none;color:var(--ink)}}.nh small{{display:block;color:var(--sub)}}
.one{{max-width:460px}}.tagski{{display:inline-block;background:#276a80;color:#fff;border-radius:999px;padding:2px 10px;font-size:13px;margin-left:6px}}</style></head><body>
<p class="pr">#アフィリエイト広告　このページには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールの宿をさがす</a></header>
<div class="phero"><div class="in">
<nav class="bc"><a href="/">トップ</a> ＞ <a href="/{RT_SLUG[p]}/">{e(fp)}</a> ＞ {e(name)}</nav>
<h1>{e(name)}{'<span class="tagski">⛷ スキー・スノボ</span>' if ski else ''}</h1>
<p class="catch">{e(r.get("note", ""))}</p>
<div class="cta">{''.join(btn)}</div>
</div></div>
<main>
<h2 id="reel">インスタで話題のリール{f"（{1+len(sib)}本）" if sib else ""}</h2>
<div class="reel one"><blockquote class="instagram-media" data-instgrm-permalink="{e(r["url"])}" data-instgrm-version="14"><a class="ig" href="{e(r["url"])}" rel="noopener" target="_blank">▶ Instagramでリールを見る</a></blockquote><div class="rt"><b>{e(r["spot"])}</b><br><small>投稿：@{e(r.get("account", ""))}（作品の権利は投稿者の方にあります）</small><a class="near" href="/#s={e(i)}">日付と人数を入れて予約する</a></div></div>
{''.join(f'<div class="reel one" style="margin-top:14px"><blockquote class="instagram-media" data-instgrm-permalink="{e(x["url"])}" data-instgrm-version="14"><a class="ig" href="{e(x["url"])}" rel="noopener" target="_blank">▶ Instagramでリールを見る</a></blockquote><div class="rt"><small>{e(x.get("note", ""))}</small><br><small>投稿：@{e(x.get("account", ""))}（作品の権利は投稿者の方にあります）</small></div></div>' for x in sib)}

{points_html}
<h2>{e(name)}の基本情報</h2>
<ul class="list"><li><b class="n">エリア</b>{e(fp)}（{e(region_of(p))}）</li><li><b class="n">予約できるサイト</b>{e(sites)}</li>{f'<li><b class="n">{e(fp)}への行き方</b>{e(acc)}</li>' if acc else ''}{f'<li><b class="n">{e(fp)}のベストシーズン</b>{e(best)}</li>' if best else ''}{f'<li><b class="n">{MON}月の{e(fp)}の見どころ</b>{e(season_now)}</li>' if season_now else ''}</ul>
<p class="note">料金・空室・送迎などの最新情報は、予約サイトや宿の公式サイトでご確認ください。</p>

{f'<h2>近くのリールの宿</h2><div class="nhs">{near_html}</div>' if near_html else ''}
{f'<h2>{e(fp)}で一緒に行きたいデートスポット</h2><ol class="spots">{date_html}</ol><p><a href="/{RT_SLUG[p]}/">{e(fp)}のカップル旅行ガイドを見る</a></p>' if date_html else ''}
{f'<h2>{e(fp)}のほかのリールの宿</h2><ul class="list">{same_html}</ul>' if same_html else ''}
{('<h2>この宿が入っている特集</h2><div class="others">' + ''.join(f'<a href="/theme/{t["slug"]}/">{e(t["name"])}</a>' for t in themes_of(name)) + '</div>') if themes_of(name) else ''}

<h2>よくある質問</h2>{faq_html}
</main>
<footer><a href="/">バズたび トップ</a> ・ <a href="/stay/">リールの宿一覧</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer>
<div class="mbar"><a href="/#s={e(i)}">この宿の空室を見る</a></div>
<script async src="https://www.instagram.com/embed.js"></script>
</body></html>
"""

def stay_hub(S, prefs):
    title = 'インスタで話題の宿一覧｜都道府県別のリールの宿・旅館・ホテル｜バズたび'
    desc = f'Instagramのリールで話題になった宿・旅館・ホテル{len(S)}軒を都道府県別にまとめました。リールで雰囲気を見て、そのまま予約ページへ進めます。'
    body = ''
    for reg, ps in REGIONS:
        rows = [(p, [x for x in S if x['pref'] == p]) for p in ps]
        rows = [(p, xs) for p, xs in rows if xs]
        if not rows: continue
        body += f'<h2>{e(reg)}</h2>' + ''.join(f'<h3><a href="/{RT_SLUG[p]}/">{e(full(p))}</a></h3><ul class="list">' + ''.join(f'<li><a href="/stay/{rid(x)}/">{e(x["stay"]["name"])}</a>{" ⛷" if x.get("ski") else ""}</li>' for x in xs) + '</ul>' for p, xs in rows)
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": f'{SITE}/stay/{rid(x)}/', "name": x['stay']['name']} for n, x in enumerate(S)]}
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/stay/">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/stay/"><meta property="og:site_name" content="バズたび">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body>
<p class="pr">#アフィリエイト広告　このサイトには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールで見る</a></header>
<main><nav class="bc"><a href="/">トップ</a> ＞ リールの宿一覧</nav>
<h1>インスタで話題の宿一覧</h1>
<p class="lead">Instagramのリールに、泊まる宿がはっきり映っているものだけを集めました（{len(S)}軒）。宿の名前から、リールと予約ページを見られます。⛷はスキー・スノボ向きの宿です。</p>
{'<p><a href="/ranking/">インスタでバズった宿ランキングを見る</a></p>' if (ROOT / 'ranking' / 'index.html').exists() else ''}
{('<p>テーマで選ぶ：' + ' ・ '.join(f'<a href="/theme/{t["slug"]}/">{e(t["name"])}</a>' for t in THEMES) + '</p>') if THEMES else ''}
{body}
</main><footer><a href="/">バズたび トップ</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer></body></html>
"""


def ranking(U):
    rows = []
    for r in U:
        st = STATS.get(code(r), {})
        if st.get('likes') and st.get('followers'):
            rows.append((st['likes'] / st['followers'], st, r))
    rows.sort(key=lambda t: -t[0])
    rows = rows[:30]
    checked = max((st.get('checked', '') for _, st, _ in rows), default='')
    ym = f'{checked[:4]}年{int(checked[5:7])}月' if checked else ''
    title = f'インスタでバズった宿ランキング{f"（{ym}版）" if ym else ""}｜リールの反響で選ぶ人気の宿｜バズたび'
    desc = f'Instagramのリールで本当に反響が大きかった宿を、フォロワー数に対するいいね数（バズ率）で順位付け。バズたびが集めた{len(U)}軒のリールの宿から独自に集計しました。'
    li = ''.join(f'<li class="rk"><span class="no">{n}</span><div><a href="/stay/{rid(r)}/"><b>{e(r["stay"]["name"])}</b></a><small>{e(full(r["pref"]))} ・ バズ率 {v*100:.1f}% ・ いいね {st["likes"]:,} ・ フォロワー {man(st["followers"])}</small></div></li>' for n, (v, st, r) in enumerate(rows, 1))
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": title, "itemListOrder": "https://schema.org/ItemListOrderDescending", "itemListElement": [{"@type": "ListItem", "position": n, "url": f'{SITE}/stay/{rid(r)}/', "name": r['stay']['name']} for n, (_, _, r) in enumerate(rows, 1)]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "バズたび", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": "バズった宿ランキング", "item": SITE + '/ranking/'}]}]
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/ranking/">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{SITE}/ranking/"><meta property="og:site_name" content="バズたび">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}
.rks{{list-style:none;padding:0;margin:0;display:grid;gap:8px}}.rk{{display:flex;gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px}}.rk .no{{flex:none;width:32px;height:32px;border-radius:50%;background:var(--brand);color:#fff;display:grid;place-items:center;font-weight:900}}.rk small{{display:block;color:var(--sub)}}.rk a{{text-decoration:none;color:var(--ink)}}</style></head><body>
<p class="pr">#アフィリエイト広告　このサイトには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールで見る</a></header>
<main><nav class="bc"><a href="/">トップ</a> ＞ バズった宿ランキング</nav>
<h1>インスタでバズった宿ランキング{f"（{ym}版）" if ym else ""}</h1>
<p class="lead">いいねの数だけで比べると、フォロワーの多い人の投稿ばかりが上に来てしまいます。そこでバズたびでは、投稿者のフォロワー数に対していいねがどれだけ付いたか（バズ率）で順位を付けました。フォロワーが少ない人の投稿でも、本当に反響が大きかった宿が分かります。</p>
<ol class="rks">{li}</ol>
<h2>集計のしかた</h2>
<ul class="list"><li><b class="n">対象</b>バズたびに載せているリールの宿（泊まる宿がはっきり映っているリールだけ）</li><li><b class="n">バズ率</b>リールのいいね数 ÷ 投稿者のフォロワー数</li><li><b class="n">集計日</b>{e(checked or "-")}（毎月見直します）</li><li><b class="n">同じ宿</b>リールが2本ある宿は、バズ率が高い方で数えています</li></ul>
<p class="note">数字は集計日の時点のものです。フォロワー数はInstagramの表示（例：1.2万）をもとにしたおおよその数です。</p>
<p><a href="/stay/">リールの宿一覧を見る</a></p>
</main><footer><a href="/">バズたび トップ</a> ・ <a href="/stay/">リールの宿一覧</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer></body></html>
"""


THEMES = json.loads((ROOT / 'tools' / 'themes.json').read_text(encoding='utf-8')) if (ROOT / 'tools' / 'themes.json').exists() else []
def theme_items(t, U):
    by = {r['stay']['name']: r for r in U}
    return [(by[n], why) for n, why in t['stays'] if n in by]

def themes_of(name):
    return [t for t in THEMES if any(n == name for n, _ in t['stays'])]

def theme_page(t, U):
    items = theme_items(t, U)
    url = f"{SITE}/theme/{t['slug']}/"
    cards = ''.join(f'<div class="reel"><blockquote class="instagram-media" data-instgrm-permalink="{e(r["url"])}" data-instgrm-version="14"><a class="ig" href="{e(r["url"])}" rel="noopener" target="_blank">▶ Instagramでリールを見る</a></blockquote><div class="rt"><b>{n}. {e(r["stay"]["name"])}</b><br><small>{e(full(r["pref"]))}</small><br>{e(why)}<br><small>投稿：@{e(r.get("account", ""))}（作品の権利は投稿者の方にあります）</small><a class="near" href="/#s={e(code(r))}">この宿の空室を見る</a><a class="more" href="/stay/{e(rid(r))}/">{e(r["stay"]["name"])}の詳しいページ</a></div></div>' for n, (r, why) in enumerate(items, 1))
    lst = ''.join(f'<li><a href="/stay/{e(rid(r))}/">{e(r["stay"]["name"])}</a>（{e(full(r["pref"]))}）</li>' for r, _ in items)
    tips = ''.join(f'<li><b class="n">{e(a)}</b>{e(b)}</li>' for a, b in t['tips'])
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    others = ''.join(f'<a href="/theme/{x["slug"]}/">{e(x["name"])}</a>' for x in THEMES if x is not t)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "バズたび", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": "テーマで選ぶ宿", "item": SITE + '/theme/'},
            {"@type": "ListItem", "position": 3, "name": t['name'], "item": url}]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": t['h1'], "itemListElement": [{"@type": "ListItem", "position": n, "url": f'{SITE}/stay/{rid(r)}/', "name": r['stay']['name']} for n, (r, _) in enumerate(items, 1)]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t['faq']]}]
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:site_name" content="バズたび">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body>
<p class="pr">#アフィリエイト広告　このページには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールの宿をさがす</a></header>
<div class="phero"><div class="in">
<nav class="bc"><a href="/">トップ</a> ＞ <a href="/theme/">テーマで選ぶ宿</a> ＞ {e(t['name'])}</nav>
<h1>{e(t['h1'])}</h1>
<p class="catch">{e(t['catch'])}</p>
<div class="cta"><a href="#list">リールで宿を見る（{len(items)}軒）</a></div>
</div></div>
<main>
<p class="lead">{e(t['lead'])}</p>
<nav class="toc"><b>このページで紹介する宿</b><ol>{lst}</ol></nav>
<h2 id="list">リールで見る{e(t['name'])}</h2>
<div class="reels">{cards}</div>
<h2>選ぶときのコツ</h2><ul class="list">{tips}</ul>
<p class="note">宿の情報はリールと投稿文をもとにバズたび編集部がまとめたものです（投稿時点）。料金・空室・送迎などの最新情報は予約サイトや宿の公式サイトでご確認ください。</p>
<h2>よくある質問</h2>{faq_html}
{f'<h2>ほかのテーマ</h2><div class="others">{others}</div>' if others else ''}
<p><a href="/stay/">リールの宿一覧を見る</a> ・ <a href="/guide/">旅先ガイド一覧</a></p>
</main>
<footer><a href="/">バズたび トップ</a> ・ <a href="/theme/">テーマで選ぶ宿</a> ・ <a href="/stay/">リールの宿一覧</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer>
<div class="mbar"><a href="#list">リールで宿を見る</a></div>
<script async src="https://www.instagram.com/embed.js"></script>
</body></html>
"""

def theme_hub(U):
    title = 'テーマで選ぶ宿｜雪見風呂・スキーなどインスタで話題の宿特集｜バズたび'
    desc = '雪見風呂の宿、スキー・スノボ向きの宿など、テーマごとにInstagramで話題のリールの宿をまとめた特集の一覧です。'
    cards = ''.join(f'<a class="card" href="/theme/{t["slug"]}/"><b>{e(t["name"])}</b><span>{e(t["catch"])}</span><small>{len(theme_items(t, U))}軒</small></a>' for t in THEMES)
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": n, "url": f'{SITE}/theme/{t["slug"]}/', "name": t['name']} for n, t in enumerate(THEMES, 1)]}
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/theme/">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/theme/"><meta property="og:site_name" content="バズたび">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}
.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin:8px 0;text-decoration:none;color:var(--ink)}}.card b{{font-size:18px;display:block}}.card span{{display:block}}.card small{{color:var(--sub)}}</style></head><body>
<p class="pr">#アフィリエイト広告　このサイトには楽天トラベル・じゃらんなどのアフィリエイト広告（PR）を含みます。</p>
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="/">リールで見る</a></header>
<main><nav class="bc"><a href="/">トップ</a> ＞ テーマで選ぶ宿</nav>
<h1>テーマで選ぶ宿</h1>
<p class="lead">バズたびに載せているリールの宿を、旅のテーマごとにまとめました。特集は少しずつ増やしています。</p>
{cards}
<p><a href="/stay/">リールの宿一覧を見る</a></p>
</main><footer><a href="/">バズたび トップ</a> ・ <a href="/stay/">リールの宿一覧</a> ・ <a href="/guide/">旅先ガイド一覧</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer></body></html>
"""

def main():
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    G, R = d['GUIDE'], d['REELS']
    prefs = [p for p in ORDER if p in G]
    GEO = d.get('GEO', {})
    S = [r for r in R if r and r.get('stay')]
    S.sort(key=lambda r: (ORDER.index(r['pref']) if r['pref'] in ORDER else 99))
    STATS.clear()
    sp = ROOT / 'data' / 'reel_stats.json'
    if sp.exists(): STATS.update(json.load(open(sp, encoding='utf-8')))
    PRI.clear()
    for r in S: PRI.setdefault(r['stay']['name'], code(r))
    U = [r for r in S if PRI[r['stay']['name']] == code(r)]
    for p in prefs:
        out = ROOT / RT_SLUG[p] / 'index.html'
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(p, G[p], [r for r in R if r['pref'] == p and r.get('stay')], prefs), encoding='utf-8')
        print('wrote', out.relative_to(ROOT))
    (ROOT / 'guide').mkdir(exist_ok=True)
    (ROOT / 'guide' / 'index.html').write_text(hub(G, R, prefs), encoding='utf-8'); print('wrote guide/index.html')
    import shutil
    if (ROOT / 'stay').exists(): shutil.rmtree(ROOT / 'stay')
    for r in U:
        o = ROOT / 'stay' / rid(r) / 'index.html'
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(stay_page(r, G, S, GEO), encoding='utf-8')
    (ROOT / 'stay' / 'index.html').write_text(stay_hub(U, prefs), encoding='utf-8'); print('wrote stay pages', len(U))
    def best_rate(r):
        c = [STATS.get(code(x), {}) for x in S if x['stay']['name'] == r['stay']['name']]
        c = [t for t in c if t.get('likes') and t.get('followers')]
        return max(c, key=lambda t: t['likes'] / t['followers']) if c else {}
    for r in U:
        b = best_rate(r)
        if b: STATS.setdefault(code(r), {}); STATS[code(r)] = {**STATS[code(r)], 'likes': b['likes'], 'followers': b['followers'], 'checked': b.get('checked', '')}
    has_rank = sum(1 for r in U if STATS.get(code(r), {}).get('likes')) >= 30
    if has_rank:
        (ROOT / 'ranking').mkdir(exist_ok=True)
        (ROOT / 'ranking' / 'index.html').write_text(ranking(U), encoding='utf-8'); print('wrote ranking')
    if (ROOT / 'theme').exists(): shutil.rmtree(ROOT / 'theme')
    for t in THEMES:
        o = ROOT / 'theme' / t['slug'] / 'index.html'
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(theme_page(t, U), encoding='utf-8'); print('wrote theme', t['slug'], len(theme_items(t, U)))
        assert len(theme_items(t, U)) == len(t['stays']), f"theme {t['slug']}: stay not found"
    if THEMES: (ROOT / 'theme' / 'index.html').write_text(theme_hub(U), encoding='utf-8')
    today = datetime.date.today().isoformat()
    urls = [(SITE + '/', 'weekly', '1.0')] + [(SITE + '/guide/', 'weekly', '0.9')] + [(f'{SITE}/{RT_SLUG[p]}/', 'weekly', '0.8') for p in prefs] + [(SITE + '/stay/', 'weekly', '0.8')] + ([(SITE + '/ranking/', 'weekly', '0.8')] if has_rank else []) + ([(SITE + '/theme/', 'weekly', '0.8')] + [(f'{SITE}/theme/{t["slug"]}/', 'weekly', '0.8') for t in THEMES] if THEMES else []) + [(f'{SITE}/stay/{rid(r)}/', 'weekly', '0.7') for r in U] + [(SITE + '/about.html', 'yearly', '0.3'), (SITE + '/privacy.html', 'yearly', '0.3')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n' for u, c, pr in urls) + '</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    # トップの「県別ガイド」リンク一覧（クローラーが見つけられるよう、普通のリンクで置く）
    links = '<!--GUIDES--><a href="/guide/">すべての旅先</a><a href="/stay/">リールの宿一覧</a>' + ('<a href="/ranking/">バズった宿ランキング</a>' if has_rank else '') + ''.join(f'<a href="/theme/{t["slug"]}/">{e(t["name"])}</a>' for t in THEMES) + ''.join(f'<a href="/{RT_SLUG[p]}/">{e(full(p))}</a>' for p in prefs) + '<!--/GUIDES-->'
    idx = re.sub(r'<!--GUIDES-->.*?<!--/GUIDES-->', links, (ROOT / 'index.html').read_text(encoding='utf-8'), flags=re.S)
    (ROOT / 'index.html').write_text(idx, encoding='utf-8')


if __name__ == '__main__':
    main()
