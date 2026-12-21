"""Run once on your own computer to get the YouTube refresh token.
1. In Google Cloud Console create an OAuth client of type "Desktop app" for a project with YouTube Data API v3 enabled.
2. python3 scripts/get_youtube_token.py
3. Paste the client ID and secret when asked (in this terminal only), sign in with the channel's Google account.
4. Copy the three printed values into GitHub > repo > Settings > Secrets and variables > Actions."""
import http.server, json, secrets, urllib.parse, urllib.request, webbrowser, getpass
cid = input("OAuth client ID: ").strip(); cs = getpass.getpass("OAuth client secret (hidden): ").strip()
state = secrets.token_urlsafe(16); redirect = "http://127.0.0.1:8765/"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": redirect, "response_type": "code", "access_type": "offline", "prompt": "consent",
    "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube", "state": state})
code = {}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if q.get("state", [""])[0] == state: code["c"] = q.get("code", [""])[0]
        self.send_response(200); self.end_headers(); self.wfile.write(b"Done. You can close this tab.")
    def log_message(self, *a): pass
print("Opening browser... if it does not open, visit:\n" + url); webbrowser.open(url)
s = http.server.HTTPServer(("127.0.0.1", 8765), H)
while "c" not in code: s.handle_request()
data = urllib.parse.urlencode({"code": code["c"], "client_id": cid, "client_secret": cs, "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))
print("\nAdd these as GitHub Actions secrets:\n  YT_CLIENT_ID     =", cid, "\n  YT_CLIENT_SECRET = (the secret you entered)\n  YT_REFRESH_TOKEN =", tok["refresh_token"])
