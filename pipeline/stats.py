"""Collects views, likes and comments of posted videos into docs/STATS.json, so new scripts can learn from what worked."""
import glob, json, os, re, sys, requests
pat = {"YT_CLIENT_ID": r"\d{6,}-[0-9a-z]+\.apps\.googleusercontent\.com", "YT_CLIENT_SECRET": r"GOCSPX-[\w-]+", "YT_REFRESH_TOKEN": r"1//[\w-]+"}
cid, csec, rtok = (re.search(p, os.environ[k]).group(0) for k, p in pat.items())
t = requests.post("https://oauth2.googleapis.com/token", data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"}, timeout=60)
if t.status_code != 200: sys.exit("YouTube sign-in failed: " + t.json().get("error", "?"))
vids = {}
for f in glob.glob("episodes/*/status.json"):
    s = json.load(open(f)); m = re.search(r"([\w-]{11})$", s.get("youtube") or "")
    if s["state"] == "posted" and m: vids[m.group(1)] = s["id"]
out, ids = [], list(vids)
for i in range(0, len(ids), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "snippet,statistics,status", "id": ",".join(ids[i:i + 50])},
                     headers={"Authorization": "Bearer " + t.json()["access_token"]}, timeout=60); r.raise_for_status()
    for v in r.json()["items"]:
        spec = json.load(open(f"episodes/{vids[v['id']]}/spec.json")); st = v.get("statistics", {})
        out.append({"id": vids[v["id"]], "title": v["snippet"]["title"], "kind": spec.get("kind", "short"), "privacy": v["status"]["privacyStatus"],
                    "published": v["snippet"]["publishedAt"], "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0))})
json.dump(sorted(out, key=lambda x: x["published"], reverse=True), open("docs/STATS.json", "w"), indent=1, ensure_ascii=False); print(len(out), "videos")
