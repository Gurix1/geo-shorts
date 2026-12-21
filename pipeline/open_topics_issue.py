import json, os, subprocess, sys
f = sys.argv[1]; ep = f.split("/")[1]; d = json.load(open(f))
for name, color in (("topics", "1d76db"), ("ready", "0e8a16"), ("posted", "5319e7")):
    subprocess.run(["gh", "label", "create", name, "--color", color, "--force"], check=False)
lines = [f"@{os.environ['OWNER']} today's topic ideas. **Reply with 1, 2 or 3**, or type your own topic.\n"]
for i, t in enumerate(d["topics"], 1):
    lines.append(f"**{i}. {t['title']}**  \n{t['angle']}  \n_Why now:_ {t.get('why_now','')}\n")
lines.append(f"\n<!-- ep:{ep} -->")
subprocess.run(["gh", "issue", "create", "--title", f"🌍 Short for {ep}: pick a topic", "--label", "topics", "--body", "\n".join(lines)], check=True)
