"""Publish final.mp4 as an Instagram Reel (resumable upload, Facebook Login for Business).
Env: IG_USER_ID, IG_ACCESS_TOKEN (long-lived Page token), optional IG_API_VERSION (default v25.0).
Usage: python pipeline/publish_instagram.py episodes/<id>   -> prints the Reel permalink"""
import json, os, sys, time, requests
ep = sys.argv[1]; spec = json.load(open(f"{ep}/spec.json"))
V = os.environ.get("IG_API_VERSION", "v25.0"); U = os.environ["IG_USER_ID"]; T = os.environ["IG_ACCESS_TOKEN"]
G = f"https://graph.facebook.com/{V}"
c = requests.post(f"{G}/{U}/media", data={"media_type": "REELS", "upload_type": "resumable", "share_to_feed": "true",
                  "caption": spec["instagram"]["caption"], "thumb_offset": str(int(spec["instagram"].get("cover_ms", 2200))),
                  "access_token": T}, timeout=60)
if c.status_code >= 300: sys.exit(f"container failed: {c.text}")
cid = c.json()["id"]; uri = c.json().get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}"
path = f"{ep}/out/final.mp4"
with open(path, "rb") as f:
    u = requests.post(uri, headers={"Authorization": f"OAuth {T}", "offset": "0", "file_size": str(os.path.getsize(path))}, data=f, timeout=1800)
if u.status_code >= 300: sys.exit(f"upload failed: {u.text}")
for _ in range(60):
    s = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": T}, timeout=60).json()
    if s.get("status_code") == "FINISHED": break
    if s.get("status_code") == "ERROR": sys.exit(f"processing failed: {s}")
    time.sleep(10)
p = requests.post(f"{G}/{U}/media_publish", data={"creation_id": cid, "access_token": T}, timeout=120)
if p.status_code >= 300: sys.exit(f"publish failed: {p.text}")
mid = p.json()["id"]
link = requests.get(f"{G}/{mid}", params={"fields": "permalink", "access_token": T}, timeout=60).json().get("permalink", mid)
print(link)
