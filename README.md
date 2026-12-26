# バズたび（buzz-tabi.com）

インスタでバズった旅行リールから、そのスポットの近くの宿（楽天トラベル・じゃらん）へワンタップで進めるサイト。

## 動線
1. 日付・人数を入れる（ブラウザに保存。画面下のボタンでいつでも変更）
2. リールを選ぶ（エリア・ジャンル・キーワードで絞り込み）
3. 「この近くの空室を見る」→ 楽天トラベルでスポットから半径5kmの空室一覧（範囲15kmも可）／じゃらんは県＋日付

## ファイル
- `data/reels.js` … リール（REELS）と場所の位置（GEO）
- `data/guide.js` … 県別ガイド（静的ページ用）
- `tools/index_template.html` → `python3 tools/build_index.py` で `index.html` を作る
- `tools/consts.js` … 見頃（SEASONAL）・県の中心（CAPITAL）・楽天の県コード（RT_SLUG）
- 県ページ：`python3 tools/export_data.py /tmp/data.json && python3 tools/build_pages.py /tmp/data.json`
- リール追加：`python3 tools/add_reels.py reels.json` → build_index → 県ページ作り直し
