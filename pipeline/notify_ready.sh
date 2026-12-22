#!/usr/bin/env bash
# Publishes the preview as a GitHub release, commits the thumbnail and asks for approval on the day's issue.
set -euo pipefail
ID="$1"; EP="episodes/$ID"; REPO="$GITHUB_REPOSITORY"
ISSUE=$(python3 -c "import json;print(json.load(open('$EP/choice.json'))['issue'])" 2>/dev/null || true)
gh release delete "ep-$ID" -y --cleanup-tag 2>/dev/null || true
gh release create "ep-$ID" "$EP/out/final.mp4" "$EP/out/thumb.jpg" --title "Episode $ID" --notes "Preview for approval" --prerelease
git config user.name geo-shorts-bot; git config user.email actions@users.noreply.github.com
git add "$EP/out/sheet.jpg" "$EP/out/timeline.log" 2>/dev/null || true; git add "$EP/out/thumb.jpg" "$EP/out/preview.jpg" "$EP/timeline.json" "$EP/out/readcheck.json" "$EP/voice.mp3" "$EP/alignment.json" 2>/dev/null || true
git commit -qm "$ID: preview" || true; git pull --rebase -q -X theirs && git push -q || true
QA=$(python3 -c "
import json,re
t=open('$EP/out/readcheck.json').read(); m=re.search(r'\{.*\}',t,re.S)
try: d=json.loads(m.group(0)); print('✅ passed' if d.get('passed') else '⚠️ issues: '+'; '.join(str(i) for i in d.get('issues',[])[:4]))
except Exception: print('not run')")
WARN=$(grep -h WARNING "$EP/out/timeline.log" || true)
TITLE=$(python3 -c "import json;print(json.load(open('$EP/spec.json'))['youtube']['title'])")
YTMETA=$(python3 -c "
import json;d=json.load(open('$EP/spec.json'))['youtube'];print('**Description:**\n\n'+'\n'.join('> '+l for l in d['description'].split('\n'))+'\n\n**Tags:** '+', '.join(d.get('tags',[])))")
CAP=$(python3 -c "import json;d=json.load(open('$EP/spec.json'));print(d.get('instagram',{}).get('caption','(long video: YouTube only)')[:400])")
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/out/final.mp4" | cut -d. -f1)
if [ "${AUTO:-}" = 1 ]; then HOW="This video is posted automatically if all quality checks pass."
else HOW="Reply **post** to publish to YouTube + Instagram · **redo: your notes** to remake · **skip** to drop it."; fi
BODY="## Ready to post ✅

<img src=\"https://github.com/$REPO/blob/main/$EP/out/thumb.jpg?raw=true\" width=\"260\"> <img src=\"https://github.com/$REPO/blob/main/$EP/out/preview.jpg?raw=true\" width=\"260\">

**▶ Watch the video (${DUR}s):** https://github.com/$REPO/releases/tag/ep-$ID

**YouTube title:** $TITLE
$YTMETA

**Instagram caption:** $CAP

Text check: $QA ${WARN:+
Timing: $WARN}

$HOW"
for l in episode ready posted; do gh label create "$l" --force >/dev/null 2>&1 || true; done
if [ -z "$ISSUE" ]; then  # test build: open its own approval issue (uploads of test-* are always private)
  case "$ID" in test-*) T="🧪 Test video: $ID"; NOTE="_Test: posting uploads it to YouTube as **private**, so only you can see it._";; *) T="🎬 $TITLE"; NOTE="";; esac
  URL=$(gh issue create --title "$T" --label episode --label ready --body "$BODY

$NOTE

<!-- ep:$ID -->"); echo "$URL"; echo "${URL##*/}" > "$EP/out/issue.txt"; exit 0
fi
gh issue comment "$ISSUE" --body "$BODY"
gh issue edit "$ISSUE" --add-label ready; echo "$ISSUE" > "$EP/out/issue.txt"
