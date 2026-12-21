#!/usr/bin/env bash
# Build one episode: voice -> timeline -> close-up imagery -> render -> mix -> thumbnail.
# Usage: pipeline/produce.sh <episode-id> [--skip-voice]                    (everything on one machine)
#        STAGE=prep|render|finish PART=0/6 pipeline/produce.sh <episode-id>   (split across machines, see produce.yml)
# QUALITY=free (default, fits GitHub's 2,000 free minutes on a private repo) or QUALITY=max (public repo / own machine).
set -euo pipefail
ID="$1"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"; EP="$ROOT/episodes/$ID"; OUT="$EP/out"; mkdir -p "$OUT"
STAGE="${STAGE:-all}"; B="$ROOT/vendor/projects/$ID"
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
if [ "$STAGE" = all ] || [ "$STAGE" = prep ]; then
[ "${2:-}" = "--skip-voice" ] || python3 "$ROOT/pipeline/voice.py" "$EP"
VDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/voice.mp3")
python3 "$ROOT/pipeline/timeline.py" "$EP" "$VDUR" | tee "$OUT/timeline.log"
DUR=$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['duration'])")
rm -rf "$B"; mkdir -p "$B"; cp "$ROOT/kit/index.html" "$B/"; cp -r "$ROOT/kit/assets" "$B/"; cp "$EP/timeline.json" "$B/"
python3 "$ROOT/pipeline/hires.py" "$EP" "$B" || echo "close-up imagery skipped"
cp "$B/timeline.json" "$EP/timeline.json"
fi
[ "$STAGE" = prep ] && exit 0
cd "$ROOT/vendor"
render() { node "$ROOT/pipeline/render.mjs" "$ID" "$@" --aspect "$ASPECT" --fps "$FPS" --ss "$SS" --gs "${GS:-$SS}" --out-size "$SIZE"; }
if [ "$STAGE" = render ]; then render "$OUT/part_$(printf %02d "${PART%%/*}").mp4" --part "$PART"; exit 0; fi
DUR=$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['duration'])")
if [ "$STAGE" = finish ]; then
  for f in "$OUT"/part_*.mp4; do echo "file '$f'"; done > "$OUT/parts.txt"; cat "$OUT/parts.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$OUT/parts.txt" -c copy "$OUT/raw.mp4"
  python3 - "$OUT/raw.mp4" "$DUR" "$FPS" <<'PY'
import subprocess, sys
n = int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",sys.argv[1]]).decode().strip().strip(","))
want = round(float(sys.argv[2]) * int(sys.argv[3])); print("frames", n, "expected", want)
if abs(n - want) > 1: sys.exit("a slice of the video is missing")
PY
else render "$OUT/raw.mp4"; fi
node core/render/readcheck.mjs "projects/$ID" --aspect "$ASPECT" > "$OUT/readcheck.json" 2>&1 || true
ffmpeg -v error -y -i "$EP/voice.mp3" -ar 48000 -ac 2 -af "volume=${VOICE_BOOST_DB:-6}dB,alimiter=limit=0.95:level=false" "$OUT/voice.wav"
python3 core/audio/mix_master.py --duration "$DUR" --bgm "$(python3 -c "import json;print(json.load(open('$EP/timeline.json'))['bgm'])")" --events-json "$EP/events.json" --voice "$OUT/voice.wav" --out "$OUT/mix.wav"
ffmpeg -v error -y -i "$OUT/raw.mp4" -i "$OUT/mix.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000" -c:a aac -b:a 256k -t "$DUR" -movflags +faststart "$OUT/final.mp4"
ffmpeg -v error -i "$OUT/final.mp4" -f null - 2>&1 | head -3 | grep . && { echo "final.mp4 failed to decode"; exit 1; } || true
node "$ROOT/pipeline/thumb.mjs" "$ID" "$OUT/thumb.jpg" "$ASPECT"
ffmpeg -v error -y -ss 2.2 -i "$OUT/final.mp4" -frames:v 1 -vf scale=540:-1 "$OUT/preview.jpg"
python3 - "$EP" <<'PY' || true
import json, math, subprocess, sys
import cv2, numpy as np
ep = sys.argv[1]; t = json.load(open(f"{ep}/timeline.json")); ims = []
for b in t["beats"]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, b["t1"] - .5)), "-i", f"{ep}/out/final.mp4", "-frames:v", "1", "-vf", "scale=300:-2" if t["kind"] != "long" else "scale=480:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
    im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if im is not None: ims.append(im)
c = 8 if t["kind"] != "long" else 5
while len(ims) % c: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(f"{ep}/out/sheet.jpg", np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [cv2.IMWRITE_JPEG_QUALITY, 80])
PY
echo "done: $OUT/final.mp4"
