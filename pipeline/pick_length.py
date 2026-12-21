"""Gives each episode its own target length and hook style, so videos don't look templated.
Usage: python3 pipeline/pick_length.py <episode-id> [short|long]
Deterministic per episode id (re-running gives the same answer), but varied across days."""
import hashlib, json, random, sys
ep, kind = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "short")
r = random.Random(int(hashlib.sha256(f"{ep}:{kind}".encode()).hexdigest(), 16))
if kind == "short":
    sec = r.choice([r.randint(32, 45), r.randint(45, 58), r.randint(50, 70)])   # skew to 45-60 s, sometimes short or long
    words = round(sec * 2.55)
else:
    sec = r.randint(6 * 60 + 20, 10 * 60 + 40)                                   # 6:20 to 10:40
    words = round(sec * 2.45)
# Script style rotates so neighbouring videos never sound the same (see docs/SPEC.md "Script styles").
import datetime, re as _re
STYLES = ["fast-facts", "investigative", "big-question"]
m = _re.match(r"(\d{4}-\d{2}-\d{2})(?:-(a|b|long))?", ep)
if m:
    day = datetime.date.fromisoformat(m.group(1)).toordinal(); slot = {"a": 0, "b": 1, "long": 2, None: 0}[m.group(2)]
    style = STYLES[(day * 2 + slot) % 3] if slot < 2 else ["investigative", "big-question"][(day // 2) % 2]
else:
    style = r.choice(STYLES)
HOOKS = {"fast-facts": ["surprising number", "map question ('look at this map')", "countdown"],
         "investigative": ["a strange detail that doesn't add up", "a document, satellite image or quote that raises a question", "one-sentence story from history"],
         "big-question": ["a 'why' question", "what-if", "contrast (X vs Y)", "myth vs reality"]}
hooks = HOOKS[style]
_unused = ["surprising number", "map question ('look at this map')", "contrast (X vs Y)", "myth vs reality",
         "what-if", "one-sentence story from history", "countdown"]
print(json.dumps({"kind": kind, "target_seconds": sec, "target_words": [round(words * .92), round(words * 1.08)],
                  "style": style, "hook_style": r.choice(hooks), "beats": [max(8, sec // 4), max(10, sec // 3)] if kind == "short" else None}))
