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

## Thumbnail
2 lines, max ~14 characters each, punchy and curious, a little witty but not clickbait or exaggerated
(no "SHOCKING", no fake claims). Pick a `beat` whose globe view fits the topic.
