#!/usr/bin/env python3
"""data/guide.js と data/reels.js を JSON に書き出す（build_pages.py 用）。要 node。
使い方: python3 tools/export_data.py /tmp/data.json"""
import sys, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent.parent
js = ("const fs=require('fs');eval(fs.readFileSync('data/guide.js','utf8')+fs.readFileSync('data/reels.js','utf8')+"
      "';process.stdout.write(JSON.stringify({GUIDE,REELS,GEO}))');")
out = subprocess.run(['node', '-e', js], cwd=root, capture_output=True, text=True, check=True).stdout
pathlib.Path(sys.argv[1]).write_text(out, encoding='utf-8')
print('wrote', sys.argv[1], len(out))
