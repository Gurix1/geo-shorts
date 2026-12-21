# What the daily Claude runs do

All times are India time (IST). Each run starts fresh: clone the repo, read this file, do one job, push, stop.
Never post anything yourself: posting only happens when the owner replies "post" on the issue.

## Run 1: topics (morning)
1. `git pull`. Today's id is the date, `YYYY-MM-DD` (IST). If `episodes/<id>/topics.json` exists, stop.
2. Research the last 48 hours of world news (web search, several queries: conflicts, trade, elections, borders,
   straits, alliances, resources). Prefer stories that are **visual on a globe** (places, routes, distances).
3. Skip topics used in `episodes/*/spec.json` in the last 30 days.
4. Write `episodes/<id>/topics.json`:
   `{"topics": [{"title": "…", "angle": "one-sentence hook", "why_now": "the news peg, with date"}, … 3 items]}`
5. Commit "<id>: topics" and push to `main`. A GitHub Action opens the issue and notifies the owner.

## Run 2: production (late morning, afternoon, evening)
1. `git pull`. Find the newest `episodes/<id>/` (last 3 days) that has `choice.json` and either no `spec.json`
   or a `redo.json`. If none, stop: nothing to do.
2. Read the choice ("1", "2", "3" refers to `topics.json`; anything else is the owner's own topic or notes).
   For a redo, read `redo.json` notes and the old spec, and change what was asked.
3. Research the chosen topic properly (5–10 sources). Check every number, date and coordinate.
4. Run `python3 pipeline/pick_length.py <id> short` for this episode's target length and hook style.
   Write `episodes/<id>/spec.json` following `docs/SPEC.md` exactly. Validate it:
   `python3 -c "import json;json.load(open('episodes/<id>/spec.json'))"`, and check every `say` phrase appears
   word-for-word in the script (ignoring [tags] and punctuation).
5. Commit "<id>: spec" and push. The `produce` Action voices, renders and sends the preview for approval.
   If a redo, also `git rm episodes/<id>/redo.json` in the same commit.
