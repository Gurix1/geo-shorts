# One-time setup (about 45 minutes)

Every key goes into **GitHub → this repo → Settings → Secrets and variables → Actions → New repository secret**.
Never paste a key into a chat, an issue or a file.

## 1. GitHub
- Settings → Actions → General → Workflow permissions: **Read and write permissions**. Save.
- Install the GitHub mobile app and turn on notifications. The daily issue mentions you, so you'll get a push.

## 2. ElevenLabs (voice)
- Profile → API keys → create a key → secret `ELEVENLABS_API_KEY`.
- Voices → your Mike voice → copy its Voice ID → secret `ELEVEN_VOICE_ID`.
- Optional variable (Variables tab) `ELEVEN_MODEL`: default `eleven_v3` (understands [whispers] tags). If v3 fails,
  the pipeline falls back to `eleven_multilingual_v2` automatically.
- Optional variable `VOICE_BOOST_DB`: how much louder the voice is than the music, default `6` (twice as loud).

## 3. YouTube
1. Google Cloud Console → new project → APIs & Services → Library → enable **YouTube Data API v3**.
2. OAuth consent screen → External → add your channel's Google account as a test user.
   Then click **Publish app** (to "In production"). Unverified is fine for your own use; without this the
   login expires every 7 days and uploads stop.
3. Credentials → Create credentials → OAuth client ID → **Desktop app**.
4. On your Mac: `python3 scripts/get_youtube_token.py`, sign in with the channel's account.
   Add the three printed values as secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
5. **Apply for the API audit now**: https://support.google.com/youtube/contact/yt_api_form
   Until Google approves it, every API upload is locked to **private** (Google's rule for new projects).
   Meanwhile, set variable `YT_PRIVACY` = `private` and publish them yourself, or download the video
   from the release link in the issue and upload it in the YouTube app.

## 4. Instagram
Your Instagram must be a Business or Creator account linked to a Facebook Page.
1. https://developers.facebook.com → My apps → Create app → type **Business**.
2. Add the **Instagram** product, using "API setup with Facebook login".
3. Tools → Graph API Explorer: choose your app, add permissions `instagram_basic`, `instagram_content_publish`,
   `pages_show_list`, `pages_read_engagement`, `business_management` → Generate token → log in.
4. Make it long-lived: Access Token Debugger → "Extend access token". Then in the Explorer call
   `GET /me/accounts` with that token. Copy your Page's `access_token` (a Page token from a long-lived
   user token doesn't expire) → secret `IG_ACCESS_TOKEN`.
5. In the Explorer call `GET /<page-id>?fields=instagram_business_account` → the id → secret `IG_USER_ID`.

## 5. Test it
Actions → produce → Run workflow → episode `test-bases`. About 15 minutes later you'll have a video
in Releases. (It needs ElevenLabs only; it reuses the test voice if you add `--skip-voice`.)

## Optional settings (Settings → Secrets and variables → Actions → Variables)
| Variable | Default | What it does |
|---|---|---|
| `QUALITY` | `free` | `free`: Shorts 1440×2560, long videos 1080p 25 fps, fits the 2,000 free minutes. `max`: Shorts supersampled, long videos 1440p 30 fps (make the repo public for unlimited free minutes, or expect a GitHub bill). |
| `VOICE_BOOST_DB` | `6` | How much louder the voice is than the music (6 = twice as loud). |
| `YT_PRIVACY` | `public` | Use `private` until Google approves the API audit. |
| `SKIP_INSTAGRAM` | – | `true` to post to YouTube only. |

## Daily flow
| When (IST) | Who | What |
|---|---|---|
| ~08:40 | Claude | posts 5 Short ideas (+3 long-video ideas every 2nd day) as an issue |
| any time | you | reply e.g. `1, 4` or `1, 4, L2`; one issue per video is created |
| ~11:50 / 14:50 / 18:50 | Claude | writes the script and scenes for your pick |
| +15 min | GitHub Actions | voice, render, thumbnail, preview comment |
| any time | you | reply `post`, `redo: your notes`, or `skip` |
| +5 min | GitHub Actions | posts to YouTube + Instagram, comments the links |

Costs: GitHub Actions free minutes (about 20 min a day, within the 2,000 free minutes a month on private repos),
ElevenLabs characters (about 900 a video), Claude usage for the daily runs.
