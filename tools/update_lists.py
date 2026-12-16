#!/usr/bin/env python3
"""data/articles.json をもとに、トップの「新着記事」・各記事の「人気記事」・sitemap.xml を作り直す。
記事を追加したら、articles.json の先頭に1件足してから実行する。"""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://fujima-droid.github.io/nyamnyam-log/"
arts = sorted(json.loads((ROOT / "data/articles.json").read_text()), key=lambda a: a["date"], reverse=True)

def block(s, name, inner):
    return re.sub(rf"(<!-- ARTICLES:{name} -->\n).*?([ \t]*<!-- /ARTICLES:{name} -->)", lambda m: m.group(1) + inner + "\n" + m.group(2), s, flags=re.S)

new = ""
for i, a in enumerate(arts[:4]):
    badge = '<span class="new">NEW</span>' if i == 0 else ""
    new += f'''            <a href="{a['file']}" class="review-item">
              <div class="thumb"><img src="images/icons/{a.get('icon','pencil')}.svg" alt=""></div>
              <div>
                <span class="d">{a['date'].replace('-', '.')}{badge}</span>
                <div class="t">{a['title']}</div>
              </div>
            </a>
'''
side = "".join(f'            <li><a href="{a["file"]}">{a["short"]}</a></li>\n' for a in arts[:6])

for f in ROOT.glob("*.html"):
    s = f.read_text(); n = block(block(s, "NEW", new.rstrip("\n")), "SIDE", side.rstrip("\n"))
    if n != s: f.write_text(n)

urls = [BASE] + [BASE + a["file"] for a in arts] + [BASE + "about.html", BASE + "privacy.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print(f"記事 {len(arts)} 件で一覧と sitemap.xml を更新しました")
