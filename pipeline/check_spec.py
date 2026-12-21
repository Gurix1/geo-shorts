"""Stops a build before any voice credits or render minutes are spent if the publishing details are weak.
Usage: python3 pipeline/check_spec.py episodes/<id>   (exit 1 + list of problems)"""
import json, re, sys
d = json.load(open(f"{sys.argv[1]}/spec.json")); y = d.get("youtube", {}); bad = []
title, desc, tags = y.get("title", ""), y.get("description", ""), y.get("tags", [])
if not 20 <= len(title) <= 70: bad.append(f"title must be 20-70 characters (is {len(title)})")
if title.isupper(): bad.append("title is all capitals")
if len(desc) < 200: bad.append("description too short (2-3 sentences + sources + credits)")
if "Sources:" not in desc or desc.split("Sources:")[-1].count("http") < 2: bad.append("description needs 'Sources:' with at least 2 links")
if "AI-generated" not in desc: bad.append("description needs the AI voice credit line")
if desc.count("#") < 3: bad.append("description needs 3 hashtags")
if "<" in title + desc or ">" in title + desc: bad.append("YouTube rejects < and > in title/description")
if not 10 <= len(tags) <= 15: bad.append(f"need 10-14 tags (has {len(tags)})")
if sum(len(t) + 3 for t in tags) > 450: bad.append("tags are over 450 characters in total")
th = d.get("thumbnail", {}); lines = th.get("lines", [])
if not 1 <= len(lines) <= 2: bad.append("thumbnail needs 1-2 lines")
if any(len(l.get("text", "")) > 16 for l in lines): bad.append("thumbnail line over 16 characters")
if "beat" not in th and "at" not in th: bad.append("thumbnail needs a beat")
if d.get("kind", "short") != "long" and len(d.get("instagram", {}).get("caption", "")) < 40: bad.append("Instagram caption missing or too short")
# ---- fact check: every number and every "biggest / first / only" shown on screen must be backed by an entry in `facts`
facts = d.get("facts", []); num = lambda x: re.findall(r"\d+(?:\.\d+)?", str(x).replace(",", ""))
known = {n for f in facts for n in num(f.get("value", "")) + num(f.get("claim", ""))}
allclaims = " ".join(f.get("claim", "") for f in facts).lower()
shown = [title] + [l.get("text", "") for l in lines]
for b in d.get("beats", []):
    shown += [h.get("text", "") for h in b.get("headline", []) + b.get("labels", [])] + [p.get("label", "") for p in b.get("props", [])]
    if b.get("counter"): shown += [str(b["counter"]["value"]), b["counter"].get("label", "")]
    for r in b.get("compare", {}).get("rows", []): shown += [r.get("display") or str(r["value"])]
    for e in b.get("timeline", {}).get("events", []): shown += [str(e["year"]), e["text"]]
    for i in b.get("list", {}).get("items", []): shown.append(i["text"])
    if b.get("card"): shown += [b["card"].get("text", ""), b["card"].get("sub", "")]
    if b.get("chart") and not b["chart"].get("source"): bad.append("chart needs a `source` link")
nums = sorted({n for x in shown for n in num(x)} - known)
if nums: bad.append("numbers on screen with no entry in `facts`: " + ", ".join(nums))
SUP = {"largest": "largest|biggest", "biggest": "largest|biggest", "most": "most", "first": "first", "only": "only", "smallest": "smallest", "longest": "longest", "richest": "richest"}
for w, pat in SUP.items():
    if any(re.search(rf"\b{w}\b", x.lower()) for x in shown) and not re.search(rf"\b({pat})\b", allclaims): bad.append(f'"{w}" is shown on screen but no fact backs it')
if len(facts) < (4 if d.get("kind", "short") != "long" else 12): bad.append("too few entries in `facts`")
for f in facts:
    if not str(f.get("source", "")).startswith("http"): bad.append("fact without a source link: " + f.get("claim", "?")[:60])
if len({f.get("source") for f in facts}) < 3: bad.append("facts need at least 3 different sources")
# ---- borders: never colour or outline countries whose borders are disputed
DISPUTED = {"356": "India", "156": "China", "586": "Pakistan", "643": "Russia", "804": "Ukraine", "376": "Israel", "275": "Palestine", "158": "Taiwan", "504": "Morocco",
            "732": "Western Sahara", "268": "Georgia", "688": "Serbia", "196": "Cyprus", "498": "Moldova", "031": "Azerbaijan", "051": "Armenia", "760": "Syria", "524": "Nepal", "064": "Bhutan", "729": "Sudan", "728": "South Sudan"}
for b in d.get("beats", []):
    for c in [str(o).zfill(3) for o in b.get("outline", [])] + [str(f["id"]).zfill(3) for f in b.get("fill", [])]:
        if c in DISPUTED: bad.append(f"do not colour or outline {DISPUTED[c]} (disputed borders): use a flag or marker instead")
if bad: print("SPEC PROBLEMS:\n- " + "\n- ".join(bad)); sys.exit(1)
print("publishing details ok")
