#!/usr/bin/env bash
# Build one episode: voice -> timeline -> close-up imagery -> render -> mix -> thumbnail.
# Usage: pipeline/produce.sh <episode-id> [--skip-voice]
# QUALITY=free (default, fits GitHub's 2,000 free minutes on a private repo) or QUALITY=max (public repo / own machine).
set -euo pipefail
ID="$1"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$ROOT/episodes/$ID"; OUT="$EP/out"; mkdir -p "$OUT"
python3 "$ROOT/pipeline/check_spec.py" "$EP"
# fail in seconds, not after the render, if something is missing
python3 -c "import numpy, scipy, cv2, requests, PIL"; for c in ffmpeg ffprobe node; do command -v "$c" >/dev/null || { echo "missing: $c"; exit 1; }; done
KIND=$(python3 -c "import json;print(json.load(open('$EP/spec.json')).get('kind','short'))")
Q="${QUALITY:-free}"
if [ "$KIND" = long ]; then ASPECT=16:9
  if [ "$Q" = max ]; then SS=1.3334; GS=1; FPS=30; SIZE=2560x1440; else SS=1; GS=1; FPS=24; SIZE=1920x1080; fi
else ASPECT=9:16
  if [ "$Q" = max ]; then SS=1.3334; GS=1.3334; FPS=30; SIZE=1440x2560; else SS=1.3334; GS=1; FPS=24; SIZE=1440x2560; fi
fi
echo "episode $ID: $KIND, $ASPECT, quality=$Q -> ${SIZE} @${FPS}fps (render scale $SS)"
[ "${2:-}" = "--skip-voice" ] || python3 "$ROOT/pipeline/voice.py" "$EP"
VDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/voice.mp3")
python3 "$ROOT/pipeline/timeline.py" "$EP" "$VDUR" | tee "$OUT/timeline.log"
DUR=$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['duration'])")
B="$ROOT/vendor/projects/$ID"; rm -rf "$B"; mkdir -p "$B"; cp "$ROOT/kit/index.html" "$B/"; cp -r "$ROOT/kit/assets" "$B/"; cp "$EP/timeline.json" "$B/"
python3 "$ROOT/pipeline/hires.py" "$EP" "$B" || echo "close-up imagery skipped"
cp "$B/timeline.json" "$EP/timeline.json"
cd "$ROOT/vendor"
node "$ROOT/pipeline/render.mjs" "$ID" "$OUT/raw.mp4" --aspect "$ASPECT" --fps "$FPS" --ss "$SS" --gs "${GS:-$SS}" --out-size "$SIZE"
node core/render/readcheck.mjs "projects/$ID" --aspect "$ASPECT" > "$OUT/readcheck.json" 2>&1 || true
ffmpeg -v error -y -i "$EP/voice.mp3" -ar 48000 -ac 2 -af "volume=${VOICE_BOOST_DB:-6}dB,alimiter=limit=0.95:level=false" "$OUT/voice.wav"
python3 core/audio/mix_master.py --duration "$DUR" --bgm "$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['bgm'])")" --events-json "$EP/events.json" --voice "$OUT/voice.wav" --out "$OUT/mix.wav"
ffmpeg -v error -y -i "$OUT/raw.mp4" -i "$OUT/mix.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000" -c:a aac -b:a 256k -t "$DUR" -movflags +faststart "$OUT/final.mp4"
ffmpeg -v error -i "$OUT/final.mp4" -f null - 2>&1 | head -3 | grep . && { echo "final.mp4 failed to decode"; exit 1; } || true
node "$ROOT/pipeline/thumb.mjs" "$ID" "$OUT/thumb.jpg" "$ASPECT"
ffmpeg -v error -y -ss 2.2 -i "$OUT/final.mp4" -frames:v 1 -vf scale=540:-1 "$OUT/preview.jpg"
echo "done: $OUT/final.mp4"
