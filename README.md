# geo-shorts

Daily geopolitics YouTube Shorts and Instagram Reels, made automatically. You approve the topic and the final video.

- `docs/SETUP.md`: one-time setup (keys, YouTube, Instagram)
- `docs/DAILY_RUNS.md`: what the scheduled Claude runs do
- `docs/SPEC.md`: how a video is described (`episodes/<id>/spec.json`)
- `kit/`: the 3D globe template and its assets (NASA Blue Marble imagery via basemap-data, Natural Earth coastlines)
- `pipeline/`: voice (ElevenLabs), timing, render, thumbnail, YouTube and Instagram publishing
- `vendor/`: rendering core from [kaomei/explainer-video](https://github.com/kaomei/explainer-video) (MIT, commit 87e202f), trimmed
- `.github/workflows/`: topics issue, production, and your replies (post / redo / skip)

Run locally: `pipeline/produce.sh <episode-id>` (needs Node 20, Python 3, ffmpeg, Chrome).

Credits: Earth imagery NASA Blue Marble / Black Marble / GIBS (cloud and night textures via three-globe, MIT). Flags: flag-icons (MIT).
