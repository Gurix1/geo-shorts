"""Decides what your reply on the daily issue means and records it in the repo."""
import json, os, re, subprocess
body = os.environ["BODY"].strip(); issue = int(os.environ["ISSUE"]); labels = json.loads(os.environ["LABELS"] or "[]")
m = re.search(r"<!-- ep:([0-9a-z-]+) -->", os.environ.get("ISSUE_BODY", ""))
out = open(os.environ["GITHUB_OUTPUT"], "a")
if not m: out.write("action=none\n"); raise SystemExit
ep = m.group(1); out.write(f"ep={ep}\n"); low = body.lower()
def say(msg): subprocess.run(["gh", "issue", "comment", str(issue), "--body", msg], check=True)
def commit(path, data, msg):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(data, open(path, "w"), indent=1)
    for c in (["git", "config", "user.name", "geo-shorts-bot"], ["git", "config", "user.email", "actions@users.noreply.github.com"],
              ["git", "add", path], ["git", "commit", "-m", msg]): subprocess.run(c, check=True)
    for _ in range(3):
        if subprocess.run(["git", "pull", "--rebase", "-q"]).returncode == 0 and subprocess.run(["git", "push", "-q"]).returncode == 0: return
    raise SystemExit("push failed")
if "ready" in labels and low in ("post", "post it", "publish", "yes post"):
    say("Publishing to YouTube and Instagram… ⏳"); out.write("action=publish\n")
elif low in ("skip", "cancel", "no"):
    say("Skipped for today."); subprocess.run(["gh", "issue", "close", str(issue)]); out.write("action=skip\n")
elif low.startswith("redo"):
    notes = body[4:].lstrip(" :–-")
    commit(f"episodes/{ep}/redo.json", {"issue": issue, "notes": notes}, f"{ep}: redo requested")
    subprocess.run(["gh", "issue", "edit", str(issue), "--remove-label", "ready"])
    say("Got it, I'll remake it at the next production run." + (f" Notes: _{notes}_" if notes else "")); out.write("action=redo\n")
elif "topics" in labels and "ready" not in labels and not os.path.exists(f"episodes/{ep}/spec.json"):
    commit(f"episodes/{ep}/choice.json", {"issue": issue, "choice": body}, f"{ep}: topic chosen")
    say("👍 Locked in. The script and video will be made at the next production run (around 11:50, 14:50 or 18:50 IST); you'll get a preview here.")
    out.write("action=choice\n")
else:
    out.write("action=none\n")
