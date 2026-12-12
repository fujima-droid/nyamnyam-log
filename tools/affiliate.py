#!/usr/bin/env python3
"""楽天の購入ボタンを、アフィリエイトリンクに変えるスクリプト。

使い方:  python3 tools/affiliate.py
config.json の rakuten_affiliate_id を読み、data-q="検索ことば" がついた
楽天ボタンのリンクを、アフィリエイトID入りのリンクに書きかえます。
何度実行しても同じ結果になります。
"""
import json, pathlib, re, urllib.parse as u

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "config.json").read_text())
aff = cfg.get("rakuten_affiliate_id", "").strip()

def rakuten(q):
    url = "https://search.rakuten.co.jp/search/mall/" + u.quote(q) + "/"
    if not aff:
        return url
    enc = u.quote(url, safe="")
    return f"https://hb.afl.rakuten.co.jp/ichiba/{aff}/?pc={enc}&link_type=text"

pat2 = re.compile(r'<a href="[^"]*" class="shop-btn rakuten" data-q="([^"]+)"')

changed = 0
for f in ROOT.glob("*.html"):
    s = f.read_text(); n = s
    n = re.sub(r'<a href="[^"]*" data-q="([^"]+)" class="btn-fill"',
               lambda m: f'<a href="{rakuten(m.group(1))}" data-q="{m.group(1)}" class="btn-fill"', n)
    n = pat2.sub(lambda m: f'<a href="{rakuten(m.group(1))}" class="shop-btn rakuten" data-q="{m.group(1)}"', n)
    if n != s:
        f.write_text(n); changed += 1
print(f"{changed} ファイルを更新しました（ID: {'あり' if aff else 'なし'}）")
