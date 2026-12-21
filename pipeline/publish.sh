#!/usr/bin/env bash
# Posts one finished video, reports on its issue and records the result in episodes/<id>/status.json.
# Usage: pipeline/publish.sh <episode-id> <issue-number> [--auto]     (--auto: only if every quality check passes)
set -uo pipefail
ID="$1"; ISSUE="$2"; MODE="${3:-}"; EP="episodes/$ID"; ERR=$(mktemp)
OWNER="${GITHUB_REPOSITORY_OWNER:-}"
save() { # state, youtube, instagram, reason
  python3 - "$EP/status.json" "$ID" "$ISSUE" "$@" <<'PY'
import datetime, json, sys
p, i, n, state, yt, ig, why = sys.argv[1:8]
json.dump({"id": i, "issue": int(n), "state": state, "youtube": yt, "instagram": ig, "reason": why,
           "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}, open(p, "w"), indent=1)
PY
  git config user.name geo-shorts-bot; git config user.email actions@users.noreply.github.com
  git add "$EP/status.json"; git commit -qm "$ID: $1"
  for _ in 1 2 3 4; do git pull --rebase -q -X theirs && git push -q && return 0; sleep 5; done; echo "could not save status"; }
if python3 -c "import json,sys;sys.exit(0 if json.load(open('$EP/status.json'))['state']=='posted' else 1)" 2>/dev/null; then
  gh issue comment "$ISSUE" --body "This video is already on YouTube, so I'm not posting it again."; exit 0; fi
if [ "$MODE" = --auto ]; then
  if ! WHY=$(python3 pipeline/gate.py "$EP"); then
    gh issue comment "$ISSUE" --body "⏸ Not posted: a quality check failed. The next daily run will fix and rebuild it.

> ${WHY}"
    save held "" "" "$WHY"; exit 0; fi; fi
if YT=$(python3 pipeline/publish_youtube.py "$EP" 2>"$ERR"); then cat "$ERR" >&2
else cat "$ERR" >&2; WHY=$(tail -n 1 "$ERR" | cut -c1-300)
  gh issue comment "$ISSUE" --body "⚠️ @$OWNER Not posted to YouTube: $WHY

Once it is fixed, reply **post** to try again."
  save failed "" "" "$WHY"; exit 1; fi
KIND=$(python3 -c "import json;print(json.load(open('$EP/spec.json')).get('kind','short'))")
if [ "$KIND" = long ]; then IG="(long video: YouTube only)"
elif [ -z "${IG_USER_ID:-}" ] || [ "${SKIP_INSTAGRAM:-}" = true ]; then IG="(Instagram not set up yet)"
else IG=$(python3 pipeline/publish_instagram.py "$EP" 2>"$ERR") || IG="❌ $(tail -n 1 "$ERR" | cut -c1-200)"; fi
gh issue comment "$ISSUE" --body "Posted ✅

- YouTube: $YT
- Instagram: $IG

Anything to improve? Write it here in your own words and the next videos will follow it."
gh issue edit "$ISSUE" --remove-label ready --add-label posted
save posted "$YT" "$IG" ""; gh issue close "$ISSUE"; exit 0
