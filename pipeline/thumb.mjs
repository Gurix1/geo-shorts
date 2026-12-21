// Renders the thumbnail still (kit/index.html?thumb=1) to a JPEG.
import { startStaticServer, REPO_ROOT } from "../vendor/core/render/server.mjs";
import { launchHeadlessBrowser } from "../vendor/core/render/browser.mjs";
const [id, out] = process.argv.slice(2);
const srv = await startStaticServer({ rootDir: REPO_ROOT }); const b = await launchHeadlessBrowser();
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on("pageerror", e => console.log("page error:", e.message));
await p.goto(`${srv.baseUrl}/projects/${id}/index.html?aspect=9:16&capture=1&thumb=1`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
await p.evaluate(() => window.seekTo(0));
await p.screenshot({ path: out, type: "jpeg", quality: 86 });
await b.close(); await srv.close(); console.log("thumbnail:", out);
