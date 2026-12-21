"""ElevenLabs voiceover with character timestamps.
Usage: python pipeline/voice.py episodes/<id>
Needs env ELEVENLABS_API_KEY, ELEVEN_VOICE_ID; optional ELEVEN_MODEL (default eleven_v3)."""
import base64, json, os, re, sys, requests
ep = sys.argv[1]
spec = json.load(open(f"{ep}/spec.json"))
key, voice = os.environ["ELEVENLABS_API_KEY"], (spec.get("voice_id") or os.environ["ELEVEN_VOICE_ID"]).strip()  # a spec can override the default voice
url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
def call(model, text):
    r = requests.post(url, headers={"xi-api-key": key, "Content-Type": "application/json"},
                      json={"text": text, "model_id": model,
                            "voice_settings": spec.get("voice_settings", {"stability": 0.5, "similarity_boost": 0.75})},
                      timeout=300)
    return r
model = os.environ.get("ELEVEN_MODEL", "eleven_v3")
text = spec["script"]
r = call(model, text)
if r.status_code == 402: sys.exit("ElevenLabs: this API key belongs to a FREE account, which can't use Voice Library voices. Create the key in the account/workspace that has the paid plan and update ELEVENLABS_API_KEY.")
if r.status_code == 401: sys.exit("ElevenLabs: the API key is wrong, expired, out of credits or lacks Text to Speech access. " + r.text[:200])
if r.status_code >= 400:
    print(f"{model} failed ({r.status_code}): {r.text[:300]} -> retrying with eleven_multilingual_v2, tags removed")
    text = re.sub(r"\[[^\]]+\]\s*", "", spec["script"])
    r = call("eleven_multilingual_v2", text)
r.raise_for_status()
d = r.json()
open(f"{ep}/voice.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
json.dump({"text": text, **d["alignment"]}, open(f"{ep}/alignment.json", "w"))
print("voice ok", len(d["alignment"]["characters"]), "chars")
