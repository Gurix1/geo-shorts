"""Upload final.mp4 to YouTube as a Short and set its thumbnail.
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, optional YT_PRIVACY (default public).
Usage: python pipeline/publish_youtube.py episodes/<id>   -> prints the video URL"""
import json, os, re, sys, requests
ep = sys.argv[1]; spec = json.load(open(f"{ep}/spec.json")); y = spec["youtube"]
def secret(name, pattern, hint):  # tolerate stray spaces, quotes, line breaks or a "NAME = " prefix pasted into the secret
    v = os.environ.get(name, ""); m = re.search(pattern, v)
    if not m: sys.exit(f"The GitHub secret {name} is {'empty' if not v.strip() else 'not in the right format'}. It should {hint}.")
    return m.group(0)
cid = secret("YT_CLIENT_ID", r"\d{6,}-[0-9a-z]+\.apps\.googleusercontent\.com", "look like 1234567890-abc123.apps.googleusercontent.com")
csec = secret("YT_CLIENT_SECRET", r"GOCSPX-[\w-]+", "start with GOCSPX-")
rtok = secret("YT_REFRESH_TOKEN", r"1//[\w-]+", "start with 1//")
tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"}, timeout=60)
def check(r, step):
    if r.status_code >= 300: sys.exit(f"{step} failed: HTTP {r.status_code} {r.text[:600]}")
if "invalid_client" in tok.text: sys.exit("Google does not recognise YT_CLIENT_ID / YT_CLIENT_SECRET (wrong or deleted client). Copy both again from Google Cloud > Clients.")
if "invalid_grant" in tok.text: sys.exit("The YouTube sign-in has expired or belongs to another client. Run get_youtube_token.py again and update YT_REFRESH_TOKEN.")
check(tok, "YouTube sign-in"); H = {"Authorization": "Bearer " + tok.json()["access_token"]}
long = spec.get("kind") == "long"
privacy = "private" if os.path.basename(ep.rstrip("/")).startswith("test-") else os.environ.get("YT_PRIVACY", "public")
title = y["title"] if long or "#shorts" in y["title"].lower() else (y["title"][:91] + " #Shorts")
desc = y["description"]
try:
    ch = json.load(open(f"{ep}/timeline.json")).get("chapters") or []
    if long and len(ch) >= 3:
        desc = "\n".join(f"{int(c['t'])//60}:{int(c['t'])%60:02d} {c['title']}" for c in ch) + "\n\n" + desc
except Exception: pass
meta = {"snippet": {"title": title[:100], "description": desc[:4900], "tags": y.get("tags", [])[:15],
                    "categoryId": y.get("categoryId", "25"), "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
path = f"{ep}/out/final.mp4"; size = os.path.getsize(path)
r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                  headers={**H, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4",
                           "X-Upload-Content-Length": str(size)}, json=meta, timeout=60)
check(r, "Starting upload")
with open(path, "rb") as f:
    up = requests.put(r.headers["Location"], headers={**H, "Content-Type": "video/mp4"}, data=f, timeout=1800)
check(up, "Upload"); vid = up.json()["id"]
t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                  headers={**H, "Content-Type": "image/jpeg"}, data=open(f"{ep}/out/thumb.jpg", "rb").read(), timeout=120)
if t.status_code >= 300: print("thumbnail not set:", t.status_code, t.text[:200], file=sys.stderr)
status = up.json().get("status", {}).get("privacyStatus")
print(f"https://youtube.com/shorts/{vid}"); print("privacy:", status, file=sys.stderr)
