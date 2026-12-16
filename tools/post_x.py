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
if not todo:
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

# 2) 投稿（URLなし：料金が安いため。config.json の x_include_url で切りかえ）
item = todo[0]
cfg = json.loads((ROOT / "config.json").read_text())
with_url = cfg.get("x_include_url", False) and item.get("url")
text = item["text"] + ("\n" + item["url"] if with_url else "")
r = requests.post("https://api.x.com/2/tweets",
                  headers={"Authorization": f"Bearer {tok['access_token']}"},
                  json={"text": text}, timeout=30)
print(r.status_code, r.text)
if r.status_code not in (200, 201):
    sys.exit(1)
posted.append({"id": item["id"], "tweet_id": r.json()["data"]["id"]})
posted_path.write_text(json.dumps(posted, ensure_ascii=False, indent=2) + "\n")
