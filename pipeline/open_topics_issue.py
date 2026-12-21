"""Opens the morning issue from episodes/<date>/topics.json: 5 Short ideas, plus 3 long-video ideas on long-video days."""
import json, os, subprocess, sys
f = sys.argv[1]; day = f.split("/")[1]; d = json.load(open(f))
for name, color in (("topics", "1d76db"), ("episode", "fbca04"), ("ready", "0e8a16"), ("posted", "5319e7")):
    subprocess.run(["gh", "label", "create", name, "--color", color, "--force"], check=False)
shorts, longs = d.get("shorts", d.get("topics", [])), d.get("long", [])
ask = "**Reply with two Short numbers**, e.g. `1, 4`" + (", plus one long video, e.g. `1, 4, L2`" if longs else "") + ". Or type your own topic."
L = [f"@{os.environ['OWNER']} today's ideas. {ask}\n", "### Shorts"]
for i, t in enumerate(shorts, 1):
    L.append(f"**{i}. {t['title']}**  \n{t['angle']}  \n_Why now:_ {t.get('why_now','')}\n")
if longs:
    L.append("### Long video (6–11 min)")
    for i, t in enumerate(longs, 1):
        L.append(f"**L{i}. {t['title']}**  \n{t['angle']}  \n_Why now:_ {t.get('why_now','')}\n")
L.append(f"\n<!-- day:{day} -->")
subprocess.run(["gh", "issue", "create", "--title", f"🌍 Ideas for {day}: pick 2 Shorts" + (" + 1 long video" if longs else ""),
                "--label", "topics", "--body", "\n".join(L)], check=True)
