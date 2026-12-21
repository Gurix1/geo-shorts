# Writing `episodes/<id>/spec.json`

The video is built entirely from this file. `pipeline/timeline.py` turns it into timed scenes by matching
every `say` phrase against the ElevenLabs voice timing, and `kit/index.html` draws a 3D satellite globe.
`episodes/test-bases/spec.json` is a complete, approved example. Copy its patterns.

## Content rules (most important)
- Audience: English-speaking, global. Geopolitics explained for a smart 16-year-old.
- **Length and hook vary per episode.** Run `python3 pipeline/pick_length.py <id> short` and follow it:
  write within `target_words`, use its `hook_style` for the first sentence, and roughly its number of `beats`.
  Never pad or cut to hit an exact number; ±10% is fine.
- Also vary the rest from day to day so the channel never looks templated: which colour is highlighted, whether
  there is a counter or comparison, the ending (question, punch line, or a "watch this space" line), and the
  thumbnail wording. Look at the last 5 `episodes/*/spec.json` and don't repeat their structure.
- Every number, date and claim must come from a source you opened today. List them in `sources` and in the YouTube description.
  If sources disagree, use the cautious figure and say "about" / "around".
- Neutral tone. No opinions on parties or leaders, no calls to action about politics. Describe, don't judge.
- Disputed borders: never draw them. Use `outline` only for clearly undisputed countries (or not at all).
- No real person's likeness, no logos, no copyrighted images. The globe and text only.
- Don't repeat a topic that appears in another `episodes/*/spec.json` within 30 days.

## Script (`script`)
Plain English with ElevenLabs v3 audio tags in square brackets, e.g.
`[intrigued] Look at this map. [short pause] Every red dot is…` Useful tags: `[intrigued] [serious] [whispers]
[short pause] [building energy] [storytelling] [confident] [scoffs]`. Use 4–8 tags, never inside a phrase you `say`.
Write numbers as words where pronunciation matters ("seven hundred and fifty").

## Script styles (rotate; `pick_length.py` tells you which one this video uses)
Write in the style's *approach*. Never copy any creator's lines, catchphrases, intros, branding or name, and never say the
video is by or like them. The narrator must not invent personal experiences (no "when I visited…").

**`fast-facts`** (inspired by fast map-fact Shorts, e.g. GeoGlobeTales):
- One punchy fact per sentence, 6–12 words each, no warm-up. A new map move, label or prop on almost every sentence.
- Numbers, places and distances do the talking. Present tense. End on the single most surprising fact.
- Visuals: lots of `props`, labels, arcs, counters; quick camera hops between places.

**`investigative`** (inspired by curious, investigative explainers, e.g. Johnny Harris):
- Curious first person plural ("let's look closer", "here's what we found"), conversational, a little suspense.
- Start from one odd detail or a document/quote that doesn't add up, follow the clues, reveal the reason.
- Show the evidence on screen: `card` with a short quote + `source`, `timeline`, map zooms that "discover" things.
- Allowed: "I wanted to know why…". Not allowed: made-up trips, meetings or experiences.

**`big-question`** (inspired by question-driven geography explainers, e.g. RealLifeLore):
- Open with one big "why / what if / how" question in the first line, then answer it step by step with logic.
- Clear signposting ("First… Second… But here's the problem…"), calm, analytical, numbers as evidence.
- Visuals: `compare`, `chart`, `list`, wide globe views that zoom in as the argument narrows. End by answering the question.

## Props (map icons)
Small icons pinned to a place; they pop in on a word and can travel along a route. Use them wherever they make a fact
concrete (a tanker in a strait, planes from a base, barrels at an oil field, a warning sign at a flashpoint):
```json
"props": [{"icon": "tanker", "lat": 26.6, "lon": 56.3, "say": "one in five barrels", "label": "21m barrels/day",
           "to": {"lat": 25.2, "lon": 57.8}, "dur": 3, "color": "yellow", "size": 38}]
```
Icons: `ship tanker plane barrel factory missile troops money warning pin gas chip nuke`. `marker` can replace lat/lon.
`to` moves it (planes/missiles turn to face the direction). 1–3 props per beat at most; fast-facts uses the most.

## Shorts vs long videos
- `"kind": "short"` (default): vertical 9:16, 35–70 s. One idea, fast visual changes every 3–5 s.
- `"kind": "long"`: widescreen 16:9, 6–11 min (use `pick_length.py <id> long`). Structure:
  cold open (15–30 s hook) → 4–7 chapters → short conclusion. Give the first beat of each chapter
  `"chapter": "Short title"` (they become YouTube chapters; first one starts at 0:00, at least 3).
  Change the visual every 6–12 s and mix scene types: globe moves, `chart`, `timeline`, `list`, `card`,
  `compare`, `counter`. Never more than 3 globe-only beats in a row. Use `card` to open chapters.
  Long videos are YouTube only (not Instagram).

## Top-level fields
```json
{
 "id": "2026-12-22",            // same as the folder name
 "title": "America's Net",
 "script": "…",
 "markers": [{"name": "Al Udeid", "lat": 25.12, "lon": 51.32, "color": "red"}],
 "beats": [ … ],
 "thumbnail": {"beat": 1, "lines": [{"text": "750 BASES", "color": "yellow", "size": 170},
                                     {"text": "0 IN THE U.S.", "color": "white", "size": 120}]},
 "youtube": {"title": "… (≤ 70 chars, #Shorts added automatically)", "description": "2–4 lines + Sources:\n- url", "tags": ["geopolitics", "…"]},
 "instagram": {"caption": "1–2 lines + 5–8 hashtags", "cover_ms": 2200},
 "sources": ["https://…"]
}
```
Marker coordinates must be real (check them). Colours: `red yellow white sky green orange` or a hex code.

## Beats
One beat per sentence or idea, a new visual every 3–5 s, usually 10–16 beats. Beat 0 starts at 0 s; every
later beat needs `say`: the **exact words** from the script where it starts (3–6 words, no tags).
```json
{
 "say": "South Korea has Camp Humphreys",
 "cam": {"lat": 37, "lon": 127.3, "alt": 1.5, "tilt": 6.5, "drift": 0},
 "headline": [{"text": "Camp Humphreys", "size": 104, "color": "yellow"},
              {"text": "Largest U.S. base abroad", "size": 56, "weight": 700, "say": "biggest base"}],
 "dots": "all",                 // first beat that shows markers: "all" or a list of names. They stay afterwards.
 "focus": ["Camp Humphreys"],   // pulsing, larger markers
 "dimOthers": false,
 "labels": [{"text": "Camp Humphreys", "marker": "Camp Humphreys", "dx": 40, "dy": 22, "align": "left", "size": 44},
            {"text": "Red Sea", "lat": 17.5, "lon": 39.6, "color": "sky", "say": "Red Sea"}],
 "arcs": [{"from": "Ramstein", "to": "Al Udeid", "say": "the bridge", "color": "yellow"}],
 "outline": ["840"],            // ISO 3166 numeric country codes, as strings
 "counter": {"value": 50000, "prefix": "", "suffix": "+", "label": "U.S. troops", "say": "fifty thousand", "size": 150},
 "compare": {"title": "Bases abroad", "rows": [{"label": "U.S.", "value": 750, "display": "~750", "color": "red"},
                                                {"label": "China", "value": 1, "display": "1", "color": "sky", "say": "one"}]},
 "net": true,                   // connect all markers (finale)
 "coverage": {"say": "out of reach"}   // red reach circles around markers (finale)
}
```
Any element with `say` appears on that word; without it, it appears at the beat start.

### Making it lively (use these in every video)
```json
"fill":  [{"id": "392", "color": "red", "alpha": 0.25, "say": "Japan"}],                 // colour a country (ISO 3166 numeric code)
"flags": [{"code": "jp", "marker": "Yokota", "size": 100, "dx": 0, "dy": -20, "say": "Japan"}],  // flag on a pole; lat/lon also works (ISO 2-letter code)
"headline": [{"text": "Japan", "flag": "jp"}],                                           // flag beside a headline; also "flag" in `compare` rows
"shots": [{"say": "over fifty thousand", "cam": {"lat": 31, "lon": 131, "alt": 1.75, "tilt": 9}}],   // extra camera moves inside a beat
"cam":   {"push": 0.018, "night": true}                                                  // push = slow zoom-in speed (default on); night = city lights (alt > 3.7)
```
```json
"routes": [{"points": [[31, 122.5], [25, 120], [1.3, 104.3]], "color": "orange", "icon": "ship", "dur": 3, "dashed": false, "hold": 1, "say": "through Suez"}],
"areas":  [{"lat": 90, "lon": 0, "radius": 10.9, "to": 7, "color": "white", "alpha": 0.4, "hold": 1, "say": "ice"}]
```
- `routes` draw a line through real waypoints ([lat, lon]) with a moving icon at its tip. Use them for shipping lanes, pipelines, flights. Put enough
  waypoints that the line never crosses land. `areas` are circles (radius in degrees, 1° = 111 km; `to` makes it grow or shrink). `hold` keeps them for more beats.
- Something new on screen every 2-3 s, a new camera move at least every 5 s. Leave 2 s or more between camera moves.
- When a country is named: colour it and/or show its flag. When something travels (oil, ships, planes, troops, gas): move a `prop` along the route.
- `night` suits secret, energy, economy or "while the world sleeps" moments. At most 1-2 beats per video.
- **Never `fill` or `outline`** a country with disputed borders (India, China, Pakistan, Russia, Ukraine, Israel, Taiwan and others: the check
  blocks them). Use a flag or marker instead.
- Shorts get word-by-word captions automatically at about y 1420. Keep the key place in the middle third of the frame, not behind them.

### Facts (the fact-check)
```json
"facts": [{"claim": "Japan hosts the most U.S. troops of any country: 54,288 (Dec 2025)", "value": "50000", "source": "https://…", "source2": "https://… (optional)"}]
```
One entry for every number, date and "biggest / first / only" in the script or on screen, each with the page where you read it.
Shorts at least 4, long videos at least 12, from at least 3 different sites.

### Panels (both formats; they dim the globe behind them)
```json
"card":     {"kicker": "Part 2", "text": "Why Hormuz matters", "sub": "one line", "source": "optional credit", "say": "…"},
"chart":    {"type": "line" | "bar", "title": "Oil through Hormuz", "unit": "million barrels/day",
             "points": [["2019", 21], ["2023", 20.9]], "prefix": "", "suffix": "m", "highlight": 1, "color": "yellow", "say": "…", "dur": 2.4},
"timeline": {"title": "How it escalated", "events": [{"year": 1979, "text": "Revolution", "say": "…"}, …]},   // 3–6 events
"list":     {"title": "Three reasons", "items": [{"text": "…", "say": "…"}, …]}                                     // 2–4 items
```
Bar `points` may carry a third value as the label shown on the bar (e.g. `["U.S.", 750, "~750"]`).
Chart and timeline data must be real and sourced.

### Camera guide
- `lat`/`lon` = the point the camera looks at. `alt` = distance from Earth's centre (Earth radius = 1).
- Whole hemisphere: `alt` 4.3–4.8, `tilt` 0, optional `drift` 1–4 (degrees of longitude per second, slow spin).
- Region (a sea, a country pair): `alt` 2.4–3.0, `tilt` 5–7.
- Close-up (a strait, an island, a base): `alt` 1.45–1.8, `tilt` 6–9.
- The top ~700 px of the frame is covered by headlines. Put the subject slightly **north** of `lat`, i.e. set
  `lat` 2–4° north of the thing you want to show in close-ups so it sits in the middle of the screen.
- Big jumps (> 60°) swoop out automatically; keep at least ~2.5 s per beat after a big jump.

### Text guide
- Headlines: 1–4 lines, max ~6 words per line. Main line 96–120, sub-lines 52–64 weight 700. Long lines shrink to fit.
- Highlight one word/number per beat in yellow; use red only for the final punch line.
- Labels: short (1–3 words), 32–46 px. Labels hidden behind headlines are dropped automatically.

## Titles, descriptions, tags
- Title: main search phrase near the front, max 70 characters, true to the video, no ALL CAPS.
- Description: 2-3 plain sentences using the main search phrase, then any limits on the data (estimates, year), then
  `Sources:` with links, then `Map imagery: NASA Blue Marble / GIBS. Voice: AI-generated (ElevenLabs).`, then 3 hashtags.
- Tags: 10-14 specific phrases (places, names, topic). Under 450 characters in total.
- Good example: `episodes/test-bases/spec.json`. Before committing, run `python3 pipeline/check_spec.py episodes/<id>` and fix
  everything it lists. The build runs the same check and stops if it fails.

## Thumbnail
2 lines, max ~14 characters each, punchy and curious, a little witty but not clickbait or exaggerated
(no "SHOCKING", no fake or misleading claims).
Pick the most striking beat (net, arcs, coverage, many markers), not a plain globe. Read the words alone: they must be true by themselves. Pick a `beat` whose globe view fits the topic.
