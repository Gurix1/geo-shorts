"""spec.json + alignment.json (+ voice duration) -> timeline.json for kit/index.html.
Every 'say' field is a phrase from the script; it is matched against the spoken
alignment to get its time. Usage: python pipeline/timeline.py episodes/<id> <voice_seconds>"""
import json, re, sys
ep, vdur = sys.argv[1], float(sys.argv[2])
spec = json.load(open(f"{ep}/spec.json"))
al = json.load(open(f"{ep}/alignment.json"))
chars, starts = al["characters"], al["character_start_times_seconds"]
# normalised spoken string with index map, skipping [tags]
norm, idx, intag = [], [], False
for i, c in enumerate(chars):
    if c == "[": intag = True
    if not intag and c.isalnum(): norm.append(c.lower()); idx.append(i)
    if c == "]": intag = False
S = "".join(norm)
OFFSET = 0.25  # mix_master places the voice 0.25 s into the track
problems = []
def key(p): return re.sub(r"[^0-9a-z]", "", re.sub(r"\[[^\]]+\]", "", p.lower()))
def find(phrase, cur):
    k = key(phrase)
    for cand in (k, key(" ".join(phrase.split()[:3])), key(" ".join(phrase.split()[:2]))):
        if not cand: continue
        j = S.find(cand, cur)
        if j < 0: j = S.find(cand)
        if j >= 0: return j, starts[idx[j]] + OFFSET
    problems.append(phrase); return None, None
beats, cur = [], 0
for n, b in enumerate(spec["beats"]):
    if n == 0: t0 = 0.0
    else:
        j, t = find(b["say"], cur)
        t0 = (t - 0.12) if t is not None else (beats[-1]["t0"] + 3)
        if j is not None: cur = j
    beats.append({"t0": round(t0, 3), "src": b, "cur": cur})
DUR = round(vdur + OFFSET + 0.9, 2)
out = []
for n, B in enumerate(beats):
    b, t0 = B["src"], B["t0"]
    t1 = beats[n + 1]["t0"] if n + 1 < len(beats) else DUR
    def at(el, k=0):
        if isinstance(el, dict) and el.get("say"):
            _, t = find(el["say"], B["cur"])
            if t is not None: return round(max(t0, t - 0.05), 3)
        return round(t0 + 0.05 + 0.3 * k, 3)
    o = {"t0": t0, "t1": t1, "cam": b["cam"], "dots": b.get("dots"), "focus": b.get("focus", []),
         "dimOthers": b.get("dimOthers", False), "outline": b.get("outline", [])}
    o["headline"] = [dict(h, at=at(h, k)) for k, h in enumerate(b.get("headline", []))]
    o["labels"] = [dict(l, at=at(l, k + 1)) for k, l in enumerate(b.get("labels", []))]
    o["arcs"] = [dict(a, at=at(a, 1)) for a in b.get("arcs", [])]
    if b.get("counter"): o["counter"] = dict(b["counter"], at=at(b["counter"]))
    if b.get("compare"):
        c = dict(b["compare"]); c["rows"] = [dict(r, at=at(r, k)) for k, r in enumerate(c["rows"])]; o["compare"] = c
    o["props"] = [dict(pr, at=at(pr, k + 1)) for k, pr in enumerate(b.get("props", []))]
    if b.get("card"): o["card"] = dict(b["card"], at=at(b["card"]))
    if b.get("chart"): o["chart"] = dict(b["chart"], at=at(b["chart"]))
    if b.get("timeline"):
        c = dict(b["timeline"]); c["at"] = at(c); c["events"] = [dict(e, at=at(e, k)) for k, e in enumerate(c["events"])]; o["timeline"] = c
    if b.get("list"):
        c = dict(b["list"]); c["items"] = [dict(e, at=at(e, k)) for k, e in enumerate(c["items"])]; o["list"] = c
    if b.get("chapter"): o["chapter"] = b["chapter"]
    if b.get("net"): o["net"] = at(b["net"] if isinstance(b["net"], dict) else {})
    if b.get("coverage"): o["coverage"] = at(b["coverage"] if isinstance(b["coverage"], dict) else {})
    out.append(o)
# sound effects: restrained, generated from the structure
ev, last = [], -9
def add(t, sfx, g):
    global last
    if sfx == "data_tick" and t - last < 0.35: return
    ev.append({"t": round(t, 2), "sfx": sfx, "gain": g}); last = t if sfx == "data_tick" else last
for n, o in enumerate(out):
    if n: add(o["t0"] - 0.1, "whoosh", 0.28)
    for h in o["headline"][1:] + o["labels"] + o["props"]: add(h["at"], "data_tick", 0.22)
    if o.get("counter"): add(o["counter"]["at"] + o["counter"].get("dur", 1.4), "impact", 0.3)
    if o.get("net") is not None: add(o["net"], "riser", 0.16)
add(out[-1]["t0"] + 0.1, "impact", 0.4)
ev.sort(key=lambda e: e["t"])
th = dict(spec.get("thumbnail", {}))
if "beat" in th: th["at"] = out[min(th.pop("beat"), len(out) - 1)]["t0"] + 1.6
chapters = [{"t": round(o["t0"], 1), "title": o["chapter"]} for o in out if o.get("chapter")]
if chapters: chapters[0]["t"] = 0.0
tl = {"id": spec["id"], "title": spec["title"], "kind": spec.get("kind", "short"), "chapters": chapters, "duration": DUR, "bgm": spec.get("bgm", "docu_drone"),
      "markers": spec.get("markers", []), "beats": out, "events": ev, "thumbnail": th}
json.dump(tl, open(f"{ep}/timeline.json", "w"), indent=1)
json.dump(ev, open(f"{ep}/events.json", "w"))
print(f"timeline ok: {len(out)} beats, {DUR}s, {len(ev)} sfx")
if problems: print("WARNING: phrases not found in the voice:", problems)
