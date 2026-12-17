#!/usr/bin/env python3
"""X の「許可する」を押すだけで、投稿用のリフレッシュトークンを GitHub に保存するスクリプト。

使い方（Claude が実行します）:
  X_CLIENT_ID=... X_CLIENT_SECRET=... python3 tools/x_login.py
1. ブラウザで X の許可画面が開く
2. 「アプリにアクセスを許可」を押す
3. 自動でトークンを受け取り、GitHub の secret X_REFRESH_TOKEN に保存して終わり
X のアプリ設定のコールバックURIには、サイトのURL（REDIRECT）が登録されている必要がある。
"""
import base64, hashlib, http.server, os, pathlib, secrets, subprocess, sys, urllib.parse, webbrowser
import json, urllib.request

CID = os.environ["X_CLIENT_ID"]
CSEC = os.environ["X_CLIENT_SECRET"]
# X に登録済みのサイトURLに戻り、サイトのページが自動でこのパソコン(127.0.0.1:8765)へ転送する
REDIRECT = "https://fujima-droid.github.io/nyamnyam-log/"
SCOPE = "tweet.read tweet.write users.read media.write offline.access"
ROOT = pathlib.Path(__file__).resolve().parent.parent

verifier = secrets.token_urlsafe(64)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
state = secrets.token_urlsafe(16)
auth_url = "https://x.com/i/oauth2/authorize?" + urllib.parse.urlencode({
    "response_type": "code", "client_id": CID, "redirect_uri": REDIRECT, "scope": SCOPE,
    "state": state, "code_challenge": challenge, "code_challenge_method": "S256"})

result = {}

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if not self.path.startswith("/callback"):
            self.send_response(404); self.end_headers(); return
        msg = "うまくいきませんでした。Claude に知らせてください。"
        if q.get("state", [""])[0] == state and "code" in q:
            form = {"grant_type": "authorization_code", "code": q["code"][0],
                    "redirect_uri": REDIRECT, "code_verifier": verifier, "client_id": CID}
            try:
                # Python の証明書設定に左右されないよう、macOS の curl で通信する
                args = ["curl", "-s", "-u", f"{CID}:{CSEC}", "https://api.x.com/2/oauth2/token"]
                for k, v in form.items():
                    args += ["--data-urlencode", f"{k}={v}"]
                out = subprocess.run(args, capture_output=True, check=True, timeout=30).stdout
                tok = json.loads(out)
                if "access_token" not in tok:
                    raise RuntimeError(out.decode()[:300])
                result["scope"] = tok.get("scope", "")
                if tok.get("refresh_token") and "tweet.write" in result["scope"]:
                    subprocess.run(["gh", "secret", "set", "X_REFRESH_TOKEN"], input=tok["refresh_token"].encode(),
                                   cwd=ROOT, check=True, capture_output=True)
                    result["ok"] = True
                    msg = "設定が完了しました！このページは閉じて大丈夫です♪"
            except Exception as e:
                result["error"] = str(e)
        elif "error" in q:
            result["error"] = q["error"][0]
        page = f'<html><meta charset="utf-8"><body style="font-family:sans-serif;text-align:center;padding:80px;font-size:22px">{msg}</body></html>'
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(page.encode())
        result["done"] = True

srv = http.server.HTTPServer(("127.0.0.1", 8765), H)
srv.timeout = 900
print("ブラウザで X の許可画面を開きます:", auth_url, flush=True)
webbrowser.open(auth_url)
while not result.get("done"):
    srv.handle_request()
    if not result:  # タイムアウト
        print("時間切れです"); sys.exit(1)
if result.get("ok"):
    print("完了: X_REFRESH_TOKEN を保存しました。scope =", result["scope"])
    (ROOT / "sns/x_state.enc").unlink(missing_ok=True)
else:
    print("失敗:", result); sys.exit(1)
