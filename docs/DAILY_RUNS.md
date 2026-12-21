# What the daily Claude runs do

All times are India time (IST). Each run starts fresh: clone the repo, read this file and `docs/SPEC.md`, do one job,
push to `main`, stop. Never post anything yourself: posting only happens when the owner replies "post" on a video's issue.

## Run 1: ideas (morning)
1. `git pull`. Today's date `D` = `YYYY-MM-DD` (IST). If `episodes/D/topics.json` exists, stop.
2. Long-video day? Yes if no `episodes/*-long/` folder exists for D-1 (one long video every 2 days).
3. Research the last 48 hours of world news (several web searches: conflicts, trade, elections, borders, straits,
   alliances, resources, sanctions). Prefer stories that are **visual on a globe** (places, routes, distances).
   Skip topics used in `episodes/*/spec.json` in the last 30 days.
4. Write `episodes/D/topics.json`:
   `{"shorts": [5 × {"title", "angle": "one-sentence hook", "why_now": "news peg with date"}],
     "long": [3 × the same]}` (omit `"long"` on non-long days). Long ideas need depth: history, several places, numbers.
5. Commit "D: ideas" and push. A GitHub Action opens the issue and notifies the owner, who replies e.g. `1, 4, L2`.
   The Action then creates one issue per picked video and writes `episodes/<id>/choice.json`
   (ids: `D-a`, `D-b`, `D-long`).

## Run 2: production (about 11:50, 14:50, 18:50)
1. `git pull`. Find every `episodes/<id>/` from the last 3 days that has `choice.json` and either no `spec.json`
   or a `redo.json`. If none, stop.
2. For each one (Shorts first, then the long video):
   - `choice.json` holds the picked topic (`topic`) and `kind` (`short` or `long`). For a redo, read `redo.json`
     notes and the old spec and change what was asked.
   - Research properly (Shorts 5–10 sources, long videos 10–20). Check every number, date and coordinate.
   - `python3 pipeline/pick_length.py <id> <kind>` gives this video's **script style**, target length, word range and
     hook style. Follow the style section in `docs/SPEC.md` closely; it changes the voice, structure and visuals.
   - Write `episodes/<id>/spec.json` following `docs/SPEC.md`. Validate: it parses as JSON, and every `say` phrase
     appears word-for-word in the script (ignoring [tags] and punctuation).
   - **Fact-check pass (separate from writing):** after the spec is done, go through the script line by line as a sceptical editor.
     Open the source page for each number, date, superlative and causal claim and confirm it says that. For anything surprising,
     find a second independent source. Fix or cut what you can't confirm, then fill in `facts`. Never keep a claim from memory alone.
3. Run `python3 pipeline/check_spec.py episodes/<id>` for each and fix everything it lists. Then commit all new specs in one commit "<ids>: specs" (and `git rm` any handled `redo.json`), push.
   The `produce` Action builds each video in parallel and posts a preview on its issue.
