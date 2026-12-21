"""Stops a build before any voice credits or render minutes are spent if the publishing details are weak.
Usage: python3 pipeline/check_spec.py episodes/<id>   (exit 1 + list of problems)"""
import json, sys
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
if bad: print("SPEC PROBLEMS:\n- " + "\n- ".join(bad)); sys.exit(1)
print("publishing details ok")
