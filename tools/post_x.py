#!/usr/bin/env python3
"""sns/queue.json のうち、まだ投稿していないものを1件だけ X に投稿する（OAuth 2.0）。

- X のリフレッシュトークンは「1回使うと新しいものに入れかわる」ため、
  新しいトークンを暗号化して sns/x_state.enc に保存し、次回はそれを使う。
  （暗号化の鍵は GitHub の secret X_STATE_KEY にあり、公開されない）
- 最初の1回だけは secret X_REFRESH_TOKEN を使う。
- 必要な secret: X_CLIENT_ID, X_CLIENT_SECRET, X_STATE_KEY, (最初だけ) X_REFRESH_TOKEN
"""
import json, os, pathlib, sys
import requests
from cryptography.fernet import Fernet

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "sns/x_state.enc"
cid = os.environ.get("X_CLIENT_ID", "")
csec = os.environ.get("X_CLIENT_SECRET", "")
key = os.environ.get("X_STATE_KEY", "")

if not (cid and csec and key):
    print("Xのキーが未登録のため、投稿をスキップしました"); sys.exit(0)
f = Fernet(key.encode())

if STATE.exists():
    refresh = f.decrypt(STATE.read_bytes()).decode()
else:
    refresh = os.environ.get("X_REFRESH_TOKEN", "")
if not refresh:
    print("リフレッシュトークンがないため、投稿をスキップしました"); sys.exit(0)

queue = json.loads((ROOT / "sns/queue.json").read_text())
posted_path = ROOT / "sns/posted.json"
posted = json.loads(posted_path.read_text())
done = {p["id"] for p in posted}
todo = [q for q in queue if q["id"] not in done]
import datetime
jst_today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
need_metrics = (jst_today.weekday() == 6 or os.environ.get("FORCE_METRICS")) and posted
if not todo and not need_metrics:
    print("投稿するものはありません"); sys.exit(0)

# 1) トークンを更新（新しいリフレッシュトークンはすぐ保存する）
r = requests.post("https://api.x.com/2/oauth2/token",
                  auth=(cid, csec),
                  data={"grant_type": "refresh_token", "refresh_token": refresh, "client_id": cid},
                  timeout=30)
if r.status_code != 200:
    print("トークンの更新に失敗:", r.status_code, r.text); sys.exit(1)
tok = r.json()
if tok.get("refresh_token"):
    STATE.write_bytes(f.encrypt(tok["refresh_token"].encode()))
scope = tok.get("scope", "")
if "tweet.write" not in scope:
    print("このトークンには投稿の権限(tweet.write)がありません。scope:", scope); sys.exit(1)

# 1.5) 週1回（日曜）、最近の投稿の反応を記録する（PDCAのC）
if need_metrics:
    ids = [p["tweet_id"] for p in posted[-20:]]
    mr = requests.get("https://api.x.com/2/tweets", params={"ids": ",".join(ids), "tweet.fields": "public_metrics,created_at"},
                      headers={"Authorization": f"Bearer {tok['access_token']}"}, timeout=30)
    print("反応の取得:", mr.status_code)
    if mr.status_code == 200:
        mpath = ROOT / "sns/metrics.json"
        hist = json.loads(mpath.read_text()) if mpath.exists() else []
        id2key = {p["tweet_id"]: p["id"] for p in posted}
        for t in mr.json().get("data", []):
            hist.append({"date": jst_today.strftime("%Y-%m-%d"), "id": id2key.get(t["id"]), "tweet_id": t["id"],
                         "created_at": t.get("created_at"), **t.get("public_metrics", {})})
        mpath.write_text(json.dumps(hist, ensure_ascii=False, indent=2) + "\n")
if not todo:
    sys.exit(0)

# 2) 投稿
#   - リンク: config.json の x_include_url が true なら付ける。本文の {url} の位置に入れる（なければ末尾）。
#   - 画像: item["image"] があればアップロードして付ける（media.write の権限がなければ画像なしで投稿）。
item = todo[0]
cfg = json.loads((ROOT / "config.json").read_text())
url = item.get("url", "") if cfg.get("x_include_url", False) else ""
text = item["text"]
if "{url}" in text:
    if url:
        text = text.replace("{url}", url)
    else:  # リンクなしのときは「▼…」の行ごと消す
        lines = text.split("\n")
        i = lines.index("{url}")
        del lines[i]
        if i > 0 and lines[i - 1].startswith("▼"):
            del lines[i - 1]
        text = "\n".join(lines)
elif url:
    text += "\n" + url
auth = {"Authorization": f"Bearer {tok['access_token']}"}
body = {"text": text}
img = item.get("image")
if img and (ROOT / img).exists():
    if "media.write" not in scope:
        print("画像の権限(media.write)がないため、画像なしで投稿します")
    else:
        with open(ROOT / img, "rb") as fp:
            mr = requests.post("https://api.x.com/2/media/upload", headers=auth,
                               files={"media": (pathlib.Path(img).name, fp, "image/png")},
                               data={"media_category": "tweet_image", "media_type": "image/png"}, timeout=60)
        print("画像のアップロード:", mr.status_code, mr.text[:300])
        if mr.status_code in (200, 201):
            d = mr.json().get("data", mr.json())
            mid = d.get("id") or d.get("media_id_string")
            if mid:
                body["media"] = {"media_ids": [str(mid)]}
r = requests.post("https://api.x.com/2/tweets", headers=auth, json=body, timeout=30)
print(r.status_code, r.text)
if r.status_code not in (200, 201):
    sys.exit(1)
posted.append({"id": item["id"], "tweet_id": r.json()["data"]["id"],
               "image": "media" in body, "url": bool(url)})
posted_path.write_text(json.dumps(posted, ensure_ascii=False, indent=2) + "\n")
