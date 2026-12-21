"""Decides what your reply means.
- On the morning ideas issue: your picks ("1, 4" / "1, 4, L2" / your own topic) -> one issue per video + choice.json
- On a video's issue: "post", "redo: notes", "skip"."""
import json, os, re, subprocess
body = re.split(r"\n\s*---\s*\n", os.environ["BODY"])[0].strip(); issue = int(os.environ["ISSUE"]); labels = json.loads(os.environ["LABELS"] or "[]")
ib = os.environ.get("ISSUE_BODY", ""); out = open(os.environ["GITHUB_OUTPUT"], "a"); low = body.lower()
def say(n, msg): subprocess.run(["gh", "issue", "comment", str(n), "--body", msg], check=True)
def git(*a): return subprocess.run(["git", *a]).returncode
def commit(paths, msg):
    git("config", "user.name", "geo-shorts-bot"); git("config", "user.email", "actions@users.noreply.github.com")
    git("add", *paths); git("commit", "-qm", msg)
    for _ in range(3):
        if git("pull", "--rebase", "-q") == 0 and git("push", "-q") == 0: return
    raise SystemExit("push failed")
def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(data, open(path, "w"), indent=1)

m_day = re.search(r"<!-- day:([0-9-]+) -->", ib); m_ep = re.search(r"<!-- ep:([0-9a-z-]+) -->", ib)
if "topics" in labels and m_day:
    day = m_day.group(1); tj = json.load(open(f"episodes/{day}/topics.json"))
    shorts, longs = tj.get("shorts", tj.get("topics", [])), tj.get("long", [])
    nums = [int(x) for x in re.findall(r"(?<![lL\d])(\d)(?!\d)", body) if 1 <= int(x) <= len(shorts)][:2]
    lpick = re.search(r"\b[lL](\d)\b", body)
    picks = []
    for slot, n in zip("ab", nums): picks.append((f"{day}-{slot}", "Short " + slot.upper(), "short", str(n), shorts[n - 1]))
    if lpick and longs and 1 <= int(lpick.group(1)) <= len(longs):
        n = int(lpick.group(1)); picks.append((f"{day}-long", "Long video", "long", f"L{n}", longs[n - 1]))
    if not picks:  # free text = the owner's own topic for one Short
        slot = "a" if not os.path.exists(f"episodes/{day}-a/choice.json") else "b"
        picks.append((f"{day}-{slot}", "Short " + slot.upper(), "short", body, {"title": body[:80], "angle": body}))
    made, paths = [], []
    for ep, label, kind, choice, topic in picks:
        if os.path.exists(f"episodes/{ep}/choice.json"): continue
        r = subprocess.run(["gh", "issue", "create", "--title", f"🎬 {label} · {day}: {topic['title'][:70]}", "--label", "episode",
                            "--body", f"{topic['title']}\n\n{topic.get('angle','')}\n\nThe script and video will be made at the next production run "
                                      f"(around 11:50, 14:50 or 18:50 IST); the preview will appear here.\n\n<!-- ep:{ep} -->"],
                           capture_output=True, text=True, check=True)
        n = int(r.stdout.strip().rstrip("/").split("/")[-1])
        write(f"episodes/{ep}/choice.json", {"issue": n, "choice": choice, "kind": kind, "topic": topic}); paths.append(f"episodes/{ep}/choice.json")
        made.append(f"- {label}: #{n}")
    if paths: commit(paths, f"{day}: picks")
    say(issue, "👍 Locked in:\n" + "\n".join(made) if made else "Those are already picked.")
    if not any(p.endswith(f"{day}-b/choice.json") for p in paths) and not os.path.exists(f"episodes/{day}-b/choice.json") and len(shorts) > 1:
        say(issue, "Only one Short picked so far. Reply with another number if you want a second one today.")
    else:
        subprocess.run(["gh", "issue", "close", str(issue)])
    out.write("action=choice\n")
elif m_ep:
    ep = m_ep.group(1); out.write(f"ep={ep}\n")
    if "ready" in labels and low in ("post", "post it", "publish", "yes post", "yes"):
        say(issue, "Publishing… ⏳"); out.write("action=publish\n")
    elif low in ("skip", "cancel", "no"):
        say(issue, "Skipped."); subprocess.run(["gh", "issue", "close", str(issue)]); out.write("action=skip\n")
    elif low.startswith("redo"):
        notes = body[4:].lstrip(" :–-"); write(f"episodes/{ep}/redo.json", {"issue": issue, "notes": notes})
        commit([f"episodes/{ep}/redo.json"], f"{ep}: redo requested")
        subprocess.run(["gh", "issue", "edit", str(issue), "--remove-label", "ready"])
        say(issue, "Got it, I'll remake it at the next production run." + (f" Notes: _{notes}_" if notes else "")); out.write("action=redo\n")
    else: out.write("action=none\n")
else:
    out.write("action=none\n")
