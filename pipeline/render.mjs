// High-quality renderer: steps the page clock, captures each frame at the target resolution
// (page is laid out at 1080x1920 or 1920x1080 and rendered at `ss` times that), encodes x264 veryfast/CRF16.
// Usage: node pipeline/render.mjs <project-id> <out.mp4> --aspect 9:16 --fps 30 --ss 1.3334 [--out-size 1440x2560] [--from 0 --to 12.5]
import { spawn } from "node:child_process";
import { startStaticServer, REPO_ROOT } from "../vendor/core/render/server.mjs";
import { launchHeadlessBrowser } from "../vendor/core/render/browser.mjs";
const [id, out, ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : d; };
const aspect = opt("--aspect", "9:16"), fps = Number(opt("--fps", "30")), ss = Number(opt("--ss", "1"));
const [vw, vh] = aspect === "9:16" ? [1080, 1920] : [1920, 1080];
const outSize = opt("--out-size", `${Math.round(vw * ss / 2) * 2}x${Math.round(vh * ss / 2) * 2}`);
const srv = await startStaticServer({ rootDir: REPO_ROOT }); const b = await launchHeadlessBrowser();
const p = await b.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: ss });
p.on("pageerror", e => console.log("page error:", e.message));
await p.goto(`${srv.baseUrl}/projects/${id}/index.html?aspect=${aspect}&capture=1&ss=${ss}&gs=${opt("--gs", String(ss))}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
const dur = await p.evaluate(() => window.EXPLAINER_META.duration);
const from = Number(opt("--from", "0")), to = Math.min(dur, Number(opt("--to", String(dur))));
let n0 = Math.round(from * fps), n1 = Math.round(to * fps);
const part = opt("--part", ""); if (part) { const [k, n] = part.split("/").map(Number), T = n1; n0 = Math.floor(T * k / n); n1 = Math.floor(T * (k + 1) / n); }  // --part 2/6 = third of six slices
const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", String(fps), "-i", "-",
  "-vf", `scale=${outSize.replace("x", ":")}:flags=lanczos,format=yuv420p`, "-c:v", "libx264", "-preset", process.env.X264_PRESET || "veryfast",
  "-crf", process.env.X264_CRF || "16", "-profile:v", "high", "-tune", "animation", "-g", String(fps * 2), "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
const t0 = Date.now();
for (let f = n0; f < n1; f++) {
  const jpg = Buffer.from(await p.evaluate(t => window.grabFrame(t), f / fps), "base64");
  if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once("drain", r));
  if ((f - n0) % (fps * 10) === 0) console.log(`frame ${f - n0}/${n1 - n0}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
ff.stdin.end(); await new Promise((r, j) => ff.on("close", c => c === 0 ? r() : j(new Error("ffmpeg " + c))));
await b.close(); await srv.close();
console.log(JSON.stringify({ ok: true, out, outSize, fps, frames: n1 - n0, seconds: ((Date.now() - t0) / 1000) | 0 }));
