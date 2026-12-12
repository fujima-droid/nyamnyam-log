#!/usr/bin/env python3
"""sns/queue.json のうち、まだ投稿していないものを1件だけ X に投稿する。
投稿したものは sns/posted.json に記録する。キーがなければ何もしない。"""
import json, os, pathlib, sys
from requests_oauthlib import OAuth1Session

ROOT = pathlib.Path(__file__).resolve().parent.parent
keys = [os.environ.get(k, "") for k in ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET")]
if not all(keys):
    print("Xのキーが未登録のため、投稿をスキップしました"); sys.exit(0)

queue = json.loads((ROOT / "sns/queue.json").read_text())
posted_path = ROOT / "sns/posted.json"
posted = json.loads(posted_path.read_text())
done = {p["id"] for p in posted}
todo = [q for q in queue if q["id"] not in done]
if not todo:
    print("投稿するものはありません"); sys.exit(0)

item = todo[0]
# URL入りの投稿は料金が高い（1件 約$0.20、URLなしは約$0.015）ため、URLは入れない。
# 記事へはプロフィールのリンクから来てもらう。config.json で x_include_url を true にすると入れる。
cfg = json.loads((ROOT / "config.json").read_text())
with_url = cfg.get("x_include_url", False) and item.get("url")
text = item["text"] + ("\n" + item["url"] if with_url else "")
s = OAuth1Session(*keys)
r = s.post("https://api.x.com/2/tweets", json={"text": text})
print(r.status_code, r.text)
if r.status_code not in (200, 201):
    sys.exit(1)
posted.append({"id": item["id"], "tweet_id": r.json()["data"]["id"]})
posted_path.write_text(json.dumps(posted, ensure_ascii=False, indent=2) + "\n")
