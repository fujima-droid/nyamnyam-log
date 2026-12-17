#!/usr/bin/env python3
"""data/articles.json をもとに、サイト全体の一覧・メニューを作り直す。
記事を追加したら、articles.json に1件足してから実行する。

作り直すもの
- 全ページのメニュー（gnav）とサイドバーの「カテゴリー」
- トップの「新着記事」、各ページの「人気記事」
- カテゴリーページ category-*.html と、記事一覧 articles.html
- sitemap.xml

articles.json の "cats" に入れられるカテゴリー: 下の CATS のキー
  ramen / snack / sauce / cafe / food / trivia / compare / guide
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://fujima-droid.github.io/nyamnyam-log/"
arts = sorted(json.loads((ROOT / "data/articles.json").read_text()), key=lambda a: a["date"], reverse=True)

# キー: (メニュー名, ページ見出し, アイコン, 表示する商品のcat（finder.js）, 説明, メニューに出すか)
CATS = {
    "food":    ("韓国食品", "韓国食品（総合）", "bowl", "all", "ラーメン、お菓子、調味料、ドリンクまで。日本で買える韓国食品をまとめてご紹介します。", True),
    "ramen":   ("ラーメン", "韓国ラーメン", "ramen", "ramen", "辛いもの、辛くないもの、汁なし麺まで。韓国ラーメンの選び方と、日本で買える定番をまとめました。", True),
    "snack":   ("お菓子", "韓国のお菓子", "candy", "snack", "ドラマにも出てくる韓国の定番おやつ。配りやすいものや、おつまみ向きのものも。", True),
    "sauce":   ("調味料", "調味料・ごはんのお供", "jar", "sauce,side", "コチュジャンやキムチ、韓国のりなど。いつものごはんを韓国風にしてくれるものを集めました。", True),
    "cafe":    ("韓国カフェ", "韓国カフェ（ドリンク・スイーツ）", "cup", "drink", "バナナ牛乳やお茶など、韓国のカフェ気分をおうちで楽しめるものをご紹介します。", True),
    "trivia":  ("豆知識", "韓国の豆知識", "sparkle", "", "ドラマを見ていて「なぜ？」と思ったことを、やさしく解説します。", True),
    "compare": ("比較記事", "比較記事", "scale", "", "「どっちを買えばいいの？」に答える、くらべる記事です。", False),
    "guide":   ("買い方ガイド", "買い方ガイド", "book", "", "近くにお店がなくても大丈夫。韓国食品の買い方・選び方のコツをまとめました。", True),
}
FOOD_CATS = {"food", "ramen", "snack", "sauce", "cafe"}


def cat_file(key):
    return f"category-{key}.html"


def arts_in(key):
    if key == "food":
        return [a for a in arts if FOOD_CATS & set(a.get("cats", []))]
    return [a for a in arts if key in a.get("cats", [])]


def nav_html(current=None):
    items = [("index.html", "home", "ホーム"), ("index.html#finder", "search", "さがす")]
    items += [(cat_file(k), v[2], v[0]) for k, v in CATS.items() if v[5]]
    items += [("index.html#ranking", "crown", "ランキング")]
    cur_attr = ' class="current"'
    lis = "".join(
        f'        <li><a href="{h}"{cur_attr if h == current else ""}><span class="ico"><img class="ic" src="images/icons/{i}.svg" alt=""></span>{t}</a></li>\n'
        for h, i, t in items)
    return f'<nav class="gnav">\n      <ul>\n{lis}      </ul>\n    </nav>'


def side_cats_html():
    lis = "".join(f'            <li><a href="{cat_file(k)}"><img class="ic" src="images/icons/{v[2]}.svg" alt=""> {v[1]}</a></li>\n'
                  for k, v in CATS.items())
    return f'<h3>カテゴリー</h3>\n          <ul>\n{lis}          </ul>'


def block(s, name, inner):
    return re.sub(rf"(<!-- ARTICLES:{name} -->\n).*?([ \t]*<!-- /ARTICLES:{name} -->)",
                  lambda m: m.group(1) + inner + "\n" + m.group(2), s, flags=re.S)


def review_items(lst, badge_first=False, indent="            "):
    out = ""
    for i, a in enumerate(lst):
        badge = '<span class="new">NEW</span>' if badge_first and i == 0 else ""
        out += f'''{indent}<a href="{a['file']}" class="review-item">
{indent}  <div class="thumb"><img src="images/icons/{a.get('icon', 'pencil')}.svg" alt=""></div>
{indent}  <div>
{indent}    <span class="d">{a['date'].replace('-', '.')}{badge}</span>
{indent}    <div class="t">{a['title']}</div>
{indent}  </div>
{indent}</a>
'''
    return out.rstrip("\n")


# ---------- カテゴリーページ・記事一覧を作る ----------
tpl = (ROOT / "korean-skin.html").read_text()
head = tpl[:tpl.index('  <div class="container">\n    <div class="layout">')]
tail = tpl[tpl.index('      <aside class="sidebar">'):]


def page(file, title, desc, h1, icon, lead, lst, prod, current):
    h = head
    h = re.sub(r"<title>.*?</title>", f"<title>{title}｜냠냠ログ</title>", h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', h)
    body = f'''  <div class="container">
    <div class="layout">

      <main class="article cat-page">
        <div class="breadcrumb"><a href="index.html">ホーム</a> ＞ {h1}</div>
        <span class="tag">カテゴリー</span>
        <h1><img class="ic" src="images/icons/{icon}.svg" alt=""> {h1}</h1>
        <p>{lead}</p>

        <h2>記事</h2>
        <div class="panel">
{review_items(lst) if lst else '          <p>記事はただいま準備中です。もうしばらくお待ちください。</p>'}
        </div>
'''
    if prod:
        body += f'''
        <h2>このカテゴリーの韓国食品</h2>
        <p class="pr-small">※プロモーションを含みます</p>
        <div class="finder-results cat-products" data-cats="{prod}"></div>
        <p>条件をしぼって探したいときは、<a href="index.html#finder">韓国食品さがし</a>もどうぞ。</p>
'''
    body += "      </main>\n\n"
    t = tail
    if prod:
        t = t.replace("</body>", '  <script src="js/finder.js"></script>\n</body>')
    (ROOT / file).write_text(h + body + t)


for k, v in CATS.items():
    page(cat_file(k), v[1], v[4], v[1], v[2], v[4], arts_in(k), v[3], cat_file(k))
page("articles.html", "記事一覧", "냠냠ログの記事一覧です。", "記事一覧", "pencil",
     "냠냠ログのすべての記事です。新しい順に並んでいます。", arts, "", None)

# ---------- 全ページのメニュー・一覧を更新 ----------
side = "".join(f'            <li><a href="{a["file"]}">{a["short"]}</a></li>\n' for a in arts[:6])
by_file = {a["file"]: a for a in arts}
for f in ROOT.glob("*.html"):
    s = f.read_text()
    cur = None
    if f.name.startswith("category-"):
        cur = f.name
    elif f.name in by_file and by_file[f.name].get("cats"):
        c = next((c for c in by_file[f.name]["cats"] if CATS.get(c, (0,) * 6)[5]), None)
        cur = cat_file(c) if c else None
    elif f.name == "index.html":
        cur = "index.html"
    n = re.sub(r'<nav class="gnav">.*?</nav>', lambda m: nav_html(cur), s, flags=re.S)
    n = re.sub(r'<h3>カテゴリー</h3>\s*<ul>.*?</ul>', lambda m: side_cats_html(), n, flags=re.S)
    n = block(block(n, "NEW", review_items(arts[:4], True)), "SIDE", side.rstrip("\n"))
    if n != s:
        f.write_text(n)

urls = [BASE] + [BASE + a["file"] for a in arts] + [BASE + cat_file(k) for k in CATS] + \
       [BASE + "articles.html", BASE + "about.html", BASE + "privacy.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print(f"記事 {len(arts)} 件で、メニュー・一覧・カテゴリーページ・sitemap.xml を更新しました")
