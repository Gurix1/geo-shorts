"""Automatic quality gate before posting. Exit 0 = good to post; otherwise prints why and exits 1.
Usage: python3 pipeline/gate.py episodes/<id>"""
import json, os, re, subprocess, sys
ep = sys.argv[1]; bad = []; spec = json.load(open(f"{ep}/spec.json")); f = f"{ep}/out/final.mp4"
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "check_spec.py"), ep], capture_output=True, text=True)
if r.returncode: bad.append(r.stdout.strip().replace("\n", " "))
try:
    m = re.search(r"\{.*\}", open(f"{ep}/out/readcheck.json").read(), re.S); d = json.loads(m.group(0))
    if not d.get("passed"): bad.append("on-screen text check failed: " + json.dumps(d)[:300])
except Exception: bad.append("on-screen text check did not run")
log = open(f"{ep}/out/timeline.log").read() if os.path.exists(f"{ep}/out/timeline.log") else ""
if "WARNING" in log: bad.append("some scenes are not matched to the voice: " + re.search(r"WARNING.*", log).group(0)[:200])
p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", f]))
dur = float(p["format"]["duration"]); long = spec.get("kind") == "long"
if not ((300 <= dur <= 900) if long else (20 <= dur <= 120)): bad.append(f"unexpected length: {dur:.0f} s")
if {s["codec_type"] for s in p["streams"]} != {"video", "audio"}: bad.append("sound or picture is missing")
e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
if not -19 < lufs < -10: bad.append(f"sound level is off ({lufs} LUFS)")
if not os.path.exists(f"{ep}/out/thumb.jpg"): bad.append("thumbnail is missing")
if bad: print("; ".join(bad)); sys.exit(1)
print("ok")
