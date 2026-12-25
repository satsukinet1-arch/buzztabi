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
.toc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:18px 0}.toc ol{margin:6px 0 0;padding-left:1.4em;columns:2;font-size:14px}
.tw{overflow-x:auto}table.acc{width:100%;border-collapse:collapse;font-size:14px;min-width:460px}table.acc th,table.acc td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left}
.pcs{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px}.pc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px}.pc small{display:block;color:var(--sub)}.pc dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:8px 0 0;font-size:14px}.pc dt{color:var(--sub)}.pc dd{margin:0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0}summary{font-weight:700;cursor:pointer}details p{margin:8px 0 0}
.others a{display:inline-block;margin:4px 6px 4px 0;padding:4px 12px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--ink);font-size:14px}
/* 2026-12 リノベーション */
body{font-family:"Hiragino Sans","Noto Sans JP",system-ui,sans-serif;padding-bottom:0}
header{max-width:1000px}.logo{display:flex;align-items:center;gap:4px}
header .hbtn{font-size:14px;font-weight:700;text-decoration:none;color:#fff;background:#d24a22;border-radius:999px;padding:8px 16px}
.phero{color:#fff;background:radial-gradient(60% 80% at 90% 0%,rgba(255,170,90,.35),transparent 60%),linear-gradient(160deg,#0a2f36,#0e5561 60%,#13707c);padding:22px 0 26px}
.phero .in{max-width:1000px;margin:0 auto;padding:0 max(4vw,16px)}
.phero nav.bc,.phero nav.bc a{color:rgba(255,255,255,.75)}
.phero h1{color:#fff;font-size:clamp(26px,4.6vw,40px);margin:8px 0 10px}
.phero .catch{font-size:clamp(15px,2vw,17px);line-height:1.8;color:rgba(255,255,255,.9);margin:0 0 14px;max-width:40em;font-weight:700}
.phero .glance{margin-top:0}.phero .glance div{background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.18)}.phero .glance small{color:rgba(255,255,255,.7)}
.phero .cta a{background:#d24a22;font-size:16px;padding:14px}.phero .cta a.sub{background:#fff;color:#0e5561;border:0}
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
.reel .ig{display:block;background:linear-gradient(160deg,#0e5561,#0a2f36);color:#fff;padding:40px 16px;text-align:center;font-weight:700;text-decoration:none}
.day{border-radius:16px}.toc{border-radius:16px}
.mbar{position:fixed;inset:auto 0 0 0;z-index:20;padding:10px max(4vw,16px) calc(10px + env(safe-area-inset-bottom));background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-top:1px solid var(--line);display:none}
.mbar a{display:block;text-align:center;background:#d24a22;color:#fff;font-weight:700;text-decoration:none;border-radius:999px;padding:13px}
@media(max-width:760px){.mbar{display:block}body{padding-bottom:76px}.toc ol{columns:1}header .hbtn{display:none}}"""


def page(p, g, reels, prefs, access, plans):
    fp, slug = full(p), RT_SLUG[p]
    url = f'{SITE}/{slug}/'
    title = f'{fp}のカップル旅行・デートガイド｜' + ('バズったリールとモデルコース' if reels else 'モデルコースと交通費の目安') + '｜バズたび'
    desc = f'{fp}のふたり旅ガイド。{g["catch"]}。定番デートスポット、モデルコース、ご当地グルメ、泊まるエリア、月ごとの見どころ、主要都市からの交通費の目安' + (f'、Instagramで話題のリール{len(reels)}本' if reels else '') + 'をまとめました。'
    gl = g['glance']
    li = lambda arr: ''.join(f'<li><b class="n">{e(a)}</b>{e(b)}</li>' for a, b in arr)
    reel_html = ''
    for cat in ['view', 'food', 'cafe', 'stay']:
        rs = [r for r in reels if r['cat'] == cat]
        if not rs: continue
        reel_html += f'<h3>{CATN[cat]}</h3><div class="reels">' + ''.join(
            f'<div class="reel"><blockquote class="instagram-media" data-instgrm-permalink="{e(r["url"])}" data-instgrm-version="14"><a class="ig" href="{e(r["url"])}" rel="noopener" target="_blank">▶ Instagramでリールを見る</a></blockquote><div class="rt"><b>{e(r["spot"])}</b><br>{e(r.get("note", ""))}{("<br><small>登場スポット：" + " ／ ".join(e(v["name"]) for v in r["spots"]) + "</small>") if r.get("spots") else ""}<br><small>投稿：@{e(r.get("account", ""))}</small></div></div>' for r in rs) + '</div>'
    course = g['course']
    days = ''.join(f'<div class="day"><b>{i + 1}日目</b><ol>' + ''.join(f'<li>{e(s)}</li>' for s in d) + '</ol></div>' for i, d in enumerate(course['days']))
    cal = ''.join(f'<tr><th>{m}月</th><td>{"、".join(e(x) for x in g["season"][str(m)])}</td></tr>' for m in range(1, 13))
    app = f'/#p={urllib.parse.quote(p)}'
    plan = app + '/plan'
    near = [q for q in prefs if q != p and region_of(q) == region_of(p)]
    others = ''.join(f'<a href="/{RT_SLUG[q]}/">{e(full(q))}</a>' for q in near + [q for q in prefs if q != p and q not in near])
    acc_rows = ''.join(f'<tr><th>{e(ORGN[a["from"]])}から</th>' + ''.join(
        f'<td>{e(next((m["h"] + "・" + m["cost"] for m in a["modes"] if m["mode"] == mode), "—"))}</td>' for mode in ('rail', 'air', 'car')) + '</tr>' for a in access)
    rec = plans[1]
    plan_cards = ''.join(f'<div class="pc"><b>{e(x["style"])}</b><small>{e(x["note"])}</small><dl><dt>日数</dt><dd>{"日帰り" if not x["nights"] else str(x["nights"]) + "泊" + str(x["nights"] + 1) + "日"}</dd><dt>移動</dt><dd>{e(x["move"])}</dd><dt>ひとり</dt><dd>約{e(x["per"])}</dd></dl></div>' for x in plans)
    rec_days = ''.join(f'<div class="day"><b>{i + 1}日目</b><ol>' + ''.join(f'<li>{e(st)}</li>' for st in d) + '</ol></div>' for i, d in enumerate(rec['days']))
    faq = [
        (f'{fp}のカップル旅行は何泊がおすすめ？', f'{gl["days"]}が目安です。' + next((v for k, v in g['basics'] if k == 'おすすめ日数'), '')),
        (f'{fp}のベストシーズンはいつ？', f'{gl["best"]}がおすすめです。' + next((v for k, v in g['basics'] if k == 'ベストシーズン'), '')),
        (f'{rec["from"]}から{fp}への行き方は？', '。'.join(v for k, v in g['basics'] if k in ('行き方',) or k.endswith('へ')) + '。'),
        (f'{fp}でカップルにおすすめのデートスポットは？', '、'.join(a for a, _ in g['date'][:4]) + 'などが定番です。'),
        (f'{fp}で泊まるならどのエリア？', '、'.join(f'{a}（{b}）' for a, b in g['stay'][:3]) + 'が選びやすいエリアです。'),
        (f'{fp}で雨の日のデートは？', '、'.join(f'{a}（{b}）' for a, b in g['rainy'][:3]) + 'など、屋内で楽しめる場所があります。'),
    ]
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    toc = [('spots', '定番デートスポット'), ('islands', '島めぐり'), ('reels', '話題のリール'), ('course', 'モデルコース'), ('access', 'アクセスと交通費の目安'), ('plans', '自動プランの例'), ('food', 'ご当地グルメ'), ('stay', '泊まるエリア'), ('season', '月ごとの見どころ'), ('tips', '失敗しないコツ'), ('faq', 'よくある質問')]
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
<header><a class="logo" href="/">バズたび</a><a class="hbtn" href="{plan}">無料でプランを作る</a></header>
<div class="phero"><div class="in">
<nav class="bc"><a href="/">トップ</a> ＞ <a href="/guide/">旅先ガイド</a> ＞ {e(region_of(p))} ＞ {e(fp)}</nav>
<h1>{e(fp)}のカップル旅行・デートガイド</h1>
<p class="catch">{e(g["catch"])}</p>
<div class="glance"><div><small>ベストシーズン</small>{e(gl["best"])}</div><div><small>おすすめ日数</small>{e(gl["days"])}</div><div><small>こんなふたりに</small>{e(gl["who"])}</div></div>
<div class="cta"><a href="{plan}">このエリアで旅行プランを作る（無料）</a><a class="sub" href="{e(rakuten(p))}" rel="sponsored noopener">楽天トラベルで{e(fp)}の宿を見る</a></div>
</div></div>
<main>

{toc_html}
<h2 id="spots">{e(fp)}の定番デートスポット</h2><ol class="spots">{li(g["date"])}</ol>

{f'<h2 id="islands">{e(fp)}の島めぐり</h2><p class="note">船や橋で渡れる島々。日帰りでも、島に泊まってゆっくり過ごすのもおすすめです。船の時刻は事前に確認してください。</p><ul class="list">' + li(g['islands']) + '</ul>' if g.get('islands') else ''}
{f'<h2 id="reels">Instagramで話題の{e(fp)}のリール</h2><p class="note">実際に投稿されて人気になったリールを、ジャンル別に集めました。投稿者の方の作品はInstagramでご覧ください。</p>' + reel_html if reel_html else ''}

<h2 id="course">モデルコース：{e(course["name"])}</h2>{days}<p class="note">{e(course.get("note", ""))}</p>

<h2 id="access">主要都市からのアクセスと交通費の目安</h2>
<p class="note">ふたり旅を想定した、往復・ひとりあたりの目安です。バズたびが距離から計算したおおよその数字で、実際の料金は時期や予約先で変わります。車はガソリン代と高速料金をふたりで割った目安です。</p>
<div class="tw"><table class="acc"><tr><th></th><th>新幹線・電車</th><th>飛行機</th><th>車</th></tr>{acc_rows}</table></div>
<p class="note">表の見方：片道の所要時間・往復の交通費（ひとり）。</p>

<h2 id="plans">バズたびの自動プランの例（{e(rec["from"])}発）</h2>
<p class="note">バズたびのプラン作成で、{e(rec["from"])}から出発した場合に自動で組んだ例です（{e(PLAN_START)}出発で計算）。距離が近いスポット同士をつないで、無理のない順番にしています。</p>
<div class="pcs">{plan_cards}</div>
<h3>「{e(rec["style"])}」の流れ</h3>{rec_days}
<p class="note">泊まるエリア：{e(rec["stay"])}</p>
<div class="cta"><a href="{plan}">出発地と日数を変えて、自分用のプランを作る</a></div>

<h2 id="food">{e(fp)}で食べたいご当地グルメ</h2><ul class="list">{li(g["food"])}</ul>

<h2 id="stay">泊まるならこのエリア</h2><ul class="list">{li(g["stay"])}</ul>
<div class="cta"><a href="{e(rakuten(p))}" rel="sponsored noopener">楽天トラベルで宿をさがす</a><a class="sub" href="{e(jalan(p))}" rel="sponsored noopener">じゃらんで宿をさがす</a></div>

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
<div class="mbar"><a href="{plan}">{e(fp)}の旅プランを無料で作る</a></div>
{'<script async src="https://www.instagram.com/embed.js"></script>' if reel_html else ''}
</body></html>
'''


def hub(G, R, prefs):
    title = 'カップル旅行・デートの旅先ガイド一覧｜都道府県別のモデルコースと話題のリール｜バズたび'
    desc = 'ふたり旅の旅先を都道府県別にまとめたガイド一覧。各県の定番デートスポット、モデルコース、ご当地グルメ、泊まるエリア、交通費の目安、Instagramで話題のリールを掲載しています。'
    body = ''
    for r, ps in REGIONS:
        have = [p for p in ps if p in G]
        if not have: continue
        body += f'<h2>{e(r)}</h2>' + ''.join(
            f'<a class="card" href="/{RT_SLUG[p]}/"><b>{e(full(p))}</b><span>{e(G[p]["catch"])}</span><small>ベスト：{e(G[p]["glance"]["best"])} ・ {e(G[p]["glance"]["days"])} {(" ・ リール" + str(sum(1 for x in R if x["pref"] == p)) + "本") if any(x["pref"] == p for x in R) else ""}</small></a>' for p in have)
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
<p class="lead">ふたり旅の行き先を、都道府県ごとにまとめています。定番デート、モデルコース、交通費の目安、話題のリールまで、1ページで旅の準備ができます。ガイドは人気の旅先から順に増やしています。</p>
{body}
</main><footer><a href="/">バズたび トップ</a> ・ <a href="/about.html">運営者情報</a> ・ <a href="/privacy.html">プライバシーポリシー</a></footer></body></html>
'''


def main():
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    G, R = d['GUIDE'], d['REELS']
    global PLAN_START; PLAN_START = d.get('planStart', '')
    prefs = [p for p in ORDER if p in G]
    for p in prefs:
        out = ROOT / RT_SLUG[p] / 'index.html'
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(p, G[p], [r for r in R if r['pref'] == p], prefs, d['access'][p], d['plans'][p]), encoding='utf-8')
        print('wrote', out.relative_to(ROOT))
    (ROOT / 'guide').mkdir(exist_ok=True)
    (ROOT / 'guide' / 'index.html').write_text(hub(G, R, prefs), encoding='utf-8'); print('wrote guide/index.html')
    today = datetime.date.today().isoformat()
    urls = [(SITE + '/', 'weekly', '1.0')] + [(SITE + '/guide/', 'weekly', '0.9')] + [(f'{SITE}/{RT_SLUG[p]}/', 'weekly', '0.8') for p in prefs] + [(SITE + '/about.html', 'yearly', '0.3'), (SITE + '/privacy.html', 'yearly', '0.3')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n' for u, c, pr in urls) + '</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    # トップの「県別ガイド」リンク一覧（クローラーが見つけられるよう、普通のリンクで置く）
    links = '<!--GUIDES--><a href="/guide/">すべての旅先</a>' + ''.join(f'<a href="/{RT_SLUG[p]}/">{e(full(p))}</a>' for p in prefs) + '<!--/GUIDES-->'
    idx = re.sub(r'<!--GUIDES-->.*?<!--/GUIDES-->', links, IDX, flags=re.S)
    (ROOT / 'index.html').write_text(idx, encoding='utf-8')


if __name__ == '__main__':
    main()
