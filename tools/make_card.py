#!/usr/bin/env python3
"""X 投稿用の画像カード（1200x675）を作る。

sns/queue.json の各項目の "card" から sns/images/{id}.png を作り、"image" に記録する。
  "card": {"label": "韓国の豆知識", "title": "韓国ドラマの\\n緑のびんの正体", "chara": "hero"}
  - title は "\\n" で改行位置を指定できる（なければ自動で折り返す）。3行まで。
  - chara は images/ のPNG名（省略時 hero）。
すでに画像がある項目は作り直さない（--force で全部作り直す）。
"""
import json, pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools/fonts"
PAPER, INK, RED, BLUE = (251, 249, 246), (28, 28, 28), (205, 46, 58), (0, 71, 160)
W, H = 1200, 675


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def wrap(draw, text, fnt, width):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if draw.textlength(cur + ch, font=fnt) > width and cur:
                # 句読点・閉じかっこは行頭に来ないよう前の行にくっつける
                if ch in "、。！？」）ー〜…":
                    cur += ch; continue
                lines.append(cur); cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines


def make(item, out):
    c = item["card"]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # 外枠＋ずらした影（サイトと同じ手描き風）
    d.rectangle((44, 44, W - 30, H - 30), fill=INK)
    d.rectangle((34, 34, W - 40, H - 40), fill=PAPER, outline=INK, width=5)
    # 上の赤・青ライン
    d.rectangle((34, 34, W // 2, 50), fill=RED)
    d.rectangle((W // 2, 34, W - 40, 50), fill=BLUE)

    # キャラクター（右側）
    ch = Image.open(ROOT / f"images/{c.get('chara', 'hero')}.png").convert("RGB")
    ch_h = 400
    ch = ch.resize((int(ch.width * ch_h / ch.height), ch_h), Image.LANCZOS)
    # ふちをぼかして紙になじませる
    mask = Image.new("L", ch.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((18, 18, ch.width - 18, ch.height - 18), 60, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    ch_x = W - 70 - ch.width
    im.paste(ch, (ch_x, 120), mask)
    title_w = ch_x - 90 - 20

    x = 90
    # ラベル（青いタグ）
    lf = font("ZenKakuGothicNew-Bold.ttf", 34)
    lw = d.textlength(c["label"], font=lf)
    d.rectangle((x, 100, x + lw + 40, 156), fill=(232, 239, 248))
    d.rectangle((x, 100, x + 8, 156), fill=BLUE)
    d.text((x + 24, 106), c["label"], font=lf, fill=BLUE)

    # タイトル（3行まで。入りきらなければ文字を小さくする）
    # 指定した改行どおりに収まる大きさを探す（だめなら自動で折り返す）
    for size in (70, 64, 58, 52, 46):
        tf = font("KleeOne-SemiBold.ttf", size)
        lines = wrap(d, c["title"], tf, title_w)
        if len(lines) <= c["title"].count("\n") + 1:
            break
    else:
        for size in (58, 52, 46):
            tf = font("KleeOne-SemiBold.ttf", size)
            lines = wrap(d, c["title"], tf, title_w)
            if len(lines) <= 3:
                break
    y = 196
    for ln in lines[:3]:
        d.text((x, y), ln, font=tf, fill=INK)
        y += int(size * 1.42)
    # タイトルの下に赤・青の下線
    d.rectangle((x, y + 8, x + 150, y + 16), fill=RED)
    d.rectangle((x + 150, y + 8, x + 300, y + 16), fill=BLUE)

    # 下の帯：サイト名
    d.line((70, H - 120, W - 76, H - 120), fill=INK, width=2)
    gf = font("Gaegu-Bold.ttf", 60)
    d.text((x, H - 112), "냠냠", font=gf, fill=INK)
    kx = x + d.textlength("냠냠", font=gf) + 4
    kf = font("KleeOne-SemiBold.ttf", 44)
    d.text((kx, H - 106), "ログ", font=kf, fill=INK)
    sx = kx + d.textlength("ログ", font=kf) + 30
    d.text((sx, H - 96), "韓国食品・お取り寄せガイド", font=font("ZenKakuGothicNew-Bold.ttf", 28), fill=INK)
    im.save(out, optimize=True)


def main():
    force = "--force" in sys.argv
    qpath = ROOT / "sns/queue.json"
    queue = json.loads(qpath.read_text())
    (ROOT / "sns/images").mkdir(exist_ok=True)
    n = 0
    for item in queue:
        if "card" not in item:
            continue
        rel = f"sns/images/{item['id']}.png"
        if force or not (ROOT / rel).exists():
            make(item, ROOT / rel); n += 1
        item["image"] = rel
    qpath.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n")
    print(f"画像を {n} 枚作りました")


if __name__ == "__main__":
    main()
