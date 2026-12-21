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
hooks = ["surprising number", "map question ('look at this map')", "contrast (X vs Y)", "myth vs reality",
         "what-if", "one-sentence story from history", "countdown"]
print(json.dumps({"kind": kind, "target_seconds": sec, "target_words": [round(words * .92), round(words * 1.08)],
                  "hook_style": r.choice(hooks), "beats": [max(8, sec // 4), max(10, sec // 3)] if kind == "short" else None}))
