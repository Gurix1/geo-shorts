// Renders the thumbnail still (kit/index.html?thumb=1) to a JPEG.
import { startStaticServer, REPO_ROOT } from "../vendor/core/render/server.mjs";
import { launchHeadlessBrowser } from "../vendor/core/render/browser.mjs";
const [id, out, aspect = "9:16"] = process.argv.slice(2);
const [vw, vh, ss] = aspect === "9:16" ? [1080, 1920, 1.3334] : [1920, 1080, 0.6667];  // 1440x2560 Short cover, 1280x720 long-video thumbnail
const srv = await startStaticServer({ rootDir: REPO_ROOT }); const b = await launchHeadlessBrowser();
const p = await b.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: ss });
p.on("pageerror", e => console.log("page error:", e.message));
await p.goto(`${srv.baseUrl}/projects/${id}/index.html?aspect=${aspect}&capture=1&thumb=1&ss=${ss}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
await p.evaluate(() => window.seekTo(0));
await p.screenshot({ path: out, type: "jpeg", quality: 88 });
await b.close(); await srv.close(); console.log("thumbnail:", out);
