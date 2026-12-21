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
out, cams = [], []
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
    o["fill"] = [dict(f, at=at(f, k)) for k, f in enumerate(b.get("fill", []))]
    o["flags"] = [dict(f, at=at(f, k + 1)) for k, f in enumerate(b.get("flags", []))]
    for kind in ("routes", "areas"):   # stay on screen for `hold` more beats after this one
        o[kind] = [dict(r, at=at(r, k), t1=(beats[n + 1 + r.get("hold", 0)]["t0"] if n + 1 + r.get("hold", 0) < len(beats) else DUR + 1)) for k, r in enumerate(b.get(kind, []))]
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
    cams.append({"t0": t0, "cam": b["cam"]})
    for sh in b.get("shots", []): cams.append({"t0": max(cams[-1]["t0"] + 1.0, at(sh)), "cam": sh["cam"]})   # extra camera moves inside a beat
# word-by-word captions for Shorts: 1-3 words at a time, broken at punctuation and pauses
caps = []
if spec.get("kind", "short") != "long" and spec.get("captions", True):
    ends = al.get("character_end_times_seconds") or starts[1:] + [starts[-1] + 0.3]
    words, w, intag = [], None, False
    for i, c in enumerate(chars + [" "]):
        if c == "[": intag = True
        if intag or c.isspace():
            if w: words.append(w); w = None
            if c == "]": intag = False
            continue
        if w is None: w = {"w": "", "t": round(starts[i] + OFFSET, 3)}
        w["w"] += c; w["e"] = ends[i] + OFFSET
    words = [x for x in words if any(ch.isalnum() for ch in x["w"])]
    grp = []
    def flush(nxt):
        if grp:
            t1 = min(grp[-1]["e"] + 0.5, nxt if nxt is not None else DUR)
            caps.append({"t0": grp[0]["t"], "t1": round(max(t1, grp[-1]["t"] + 0.15), 3),
                         "words": [{"w": re.sub(r"[.,;:…]+$", "", x["w"]).strip('"“”') if x["w"][-3:] != "U.S." and not re.search(r"[A-Z]\.[A-Z]\.$", x["w"]) else x["w"], "t": x["t"]} for x in grp]}); grp.clear()
    clause = []
    def split(ws):  # best split into 1-4 word chunks: about 3 words, max 20 characters, no lonely leftovers
        best = {0: (0, [])}
        for e in range(1, len(ws) + 1):
            for b0 in range(max(0, e - 4), e):
                n, ln = e - b0, len(" ".join(x["w"] for x in ws[b0:e]))
                cost = best[b0][0] + (n - 3) ** 2 + (5 if n == 1 and len(ws) > 1 else 0) + (50 if ln > 20 and n > 1 else 0)
                if e not in best or cost < best[e][0]: best[e] = (cost, best[b0][1] + [(b0, e)])
        return best[len(ws)][1]
    for k, x in enumerate(words):
        clause.append(x); nx = words[k + 1] if k + 1 < len(words) else None
        stop = re.search(r"[.,;:?!…]$", x["w"]) and not re.search(r"[A-Z]\.[A-Z]\.$", x["w"])
        if stop or nx is None or nx["t"] - x["e"] > 0.45:
            parts = split(clause)
            for q, (b0, e) in enumerate(parts):
                grp.extend(clause[b0:e]); flush(clause[e]["t"] if e < len(clause) else (nx["t"] if nx else None))
            clause.clear()
    flush(None)
# sound effects: restrained, generated from the structure
ev, last = [], -9
def add(t, sfx, g):
    global last
    if sfx == "data_tick" and t - last < 0.35: return
    ev.append({"t": round(t, 2), "sfx": sfx, "gain": g}); last = t if sfx == "data_tick" else last
for n, o in enumerate(out):
    if n: add(o["t0"] - 0.1, "whoosh", 0.28)
    for h in o["headline"][1:] + o["labels"] + o["props"] + o["flags"] + o["routes"]: add(h["at"], "data_tick", 0.22)
    if o.get("counter"): add(o["counter"]["at"] + o["counter"].get("dur", 1.4), "impact", 0.3)
    if o.get("net") is not None: add(o["net"], "riser", 0.16)
add(out[-1]["t0"] + 0.1, "impact", 0.4)
ev.sort(key=lambda e: e["t"])
th = dict(spec.get("thumbnail", {}))
if "beat" in th: th["at"] = out[min(th.pop("beat"), len(out) - 1)]["t0"] + 1.6
chapters = [{"t": round(o["t0"], 1), "title": o["chapter"]} for o in out if o.get("chapter")]
if chapters: chapters[0]["t"] = 0.0
tl = {"id": spec["id"], "title": spec["title"], "kind": spec.get("kind", "short"), "chapters": chapters, "duration": DUR, "bgm": spec.get("bgm", "docu_drone"),
      "markers": spec.get("markers", []), "beats": out, "cams": cams, "captions": caps, "events": ev, "thumbnail": th}
json.dump(tl, open(f"{ep}/timeline.json", "w"), indent=1)
json.dump(ev, open(f"{ep}/events.json", "w"))
print(f"timeline ok: {len(out)} beats, {DUR}s, {len(ev)} sfx")
if problems: print("WARNING: phrases not found in the voice:", problems)
cuts = [c["t0"] for c in cams] + [DUR]
slow = [f"{a:.0f}-{b:.0f}s" for a, b in zip(cuts, cuts[1:]) if b - a > (5.5 if tl["kind"] != "long" else 14)]
if slow: print("NOTE: no camera change for a while at", ", ".join(slow), "- add `shots`")
