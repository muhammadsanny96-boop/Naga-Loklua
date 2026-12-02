/**
 * Resumable Chunked Local Renderer for NAGA LOKLUA: MISTERI LEGENDA SUNGAI AMANDIT
 * Supports Preview Mode (540x960 @ 24fps) and Final Production Mode (1080x1920 @ 30fps).
 * Automatically cleans temporary Chrome profiles after each chunk to keep disk usage minimal.
 *
 * Usage:
 *   node scripts/render_chunks.mjs --mode preview
 *   node scripts/render_chunks.mjs --mode final [--concurrency 3]
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const args = process.argv.slice(2);
const getArg = (flag, fallback) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const hasFlag = (flag) => args.includes(flag);

const mode = getArg("--mode", "preview");
const isFinal = mode === "final";
const forceOverwrite = hasFlag("--force") || process.env.FORCE === "1";

const outBase = path.resolve(
  getArg("--out-dir", path.join(ROOT, "out", isFinal ? "final" : "preview")),
);
const chunksDir = path.join(outBase, "chunks");
fs.mkdirSync(chunksDir, { recursive: true });

const remotionTmp = process.env.REMOTION_TMP || path.join(ROOT, ".tmp", "remotion-tmp");
fs.mkdirSync(remotionTmp, { recursive: true });
process.env.REMOTION_TMP = remotionTmp;
process.env.TEMP = remotionTmp;
process.env.TMP = remotionTmp;

function cleanTmpProfiles() {
  if (!fs.existsSync(remotionTmp)) return;
  for (const entry of fs.readdirSync(remotionTmp)) {
    if (
      entry.startsWith("remotion-webpack-bundle-") ||
      entry.startsWith("puppeteer_dev_chrome_profile-")
    ) {
      try {
        fs.rmSync(path.join(remotionTmp, entry), { recursive: true, force: true });
      } catch {}
    }
  }
}

cleanTmpProfiles();

const { bundle } = await import("@remotion/bundler");
const { renderMedia, selectComposition } = await import("@remotion/renderer");

const isLinux = process.platform === "linux";
const glBackend = process.env.REMOTION_GL || (isLinux ? "swangle" : "angle");
const chromiumOptions = { gl: glBackend };

const winChrome = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const browserExecutable =
  process.env.CHROME_PATH || (!isLinux && fs.existsSync(winChrome) ? winChrome : undefined);

const compositionId = isFinal ? "NagaLokluaFinal" : "NagaLokluaPreview";
const scale = isFinal ? 1.0 : 0.5;
const crf = isFinal ? 16 : 24;
const jpegQuality = isFinal ? 95 : 85;
const chunkFrames = isFinal ? 360 : 480;
const concurrency = Number(getArg("--concurrency", process.env.CONCURRENCY || "3"));

const inputProps = {
  fxDetail: isFinal ? 1.0 : 0.65,
  muted: true,
};

console.log(`=== NAGA LOKLUA RENDERER [${mode.toUpperCase()}] ===`);
console.log(`  Platform: ${process.platform} | GL Backend: ${glBackend} | Concurrency: ${concurrency}`);
console.log(`  Output Chunks Dir: ${chunksDir}`);

const bundleDir = path.join(ROOT, ".tmp", "bundle-persistent");
fs.rmSync(bundleDir, { recursive: true, force: true });
fs.mkdirSync(bundleDir, { recursive: true });

const tBundle = Date.now();
const serveUrl = await bundle({
  entryPoint: path.join(ROOT, "src", "index.ts"),
  publicDir: path.join(ROOT, "public"),
  outDir: bundleDir,
});
console.log(`Bundled in ${((Date.now() - tBundle) / 1000).toFixed(1)}s`);

const composition = await selectComposition({
  serveUrl,
  id: compositionId,
  inputProps,
  browserExecutable,
  chromiumOptions,
});

const totalFrames = composition.durationInFrames;
const numChunks = Math.ceil(totalFrames / chunkFrames);
const allChunks = Array.from({ length: numChunks }, (_, i) => ({
  idx: i,
  a: i * chunkFrames,
  b: Math.min(totalFrames - 1, (i + 1) * chunkFrames - 1),
}));

const reqChunksArg = getArg("--chunks", "");
const reqIdxs = reqChunksArg
  ? reqChunksArg.split(",").map((s) => Number(s.trim()))
  : allChunks.map((c) => c.idx);

fs.writeFileSync(
  path.join(outBase, "manifest.json"),
  JSON.stringify(
    {
      mode,
      compositionId,
      width: Math.round(composition.width * scale),
      height: Math.round(composition.height * scale),
      fps: composition.fps,
      totalFrames,
      numChunks,
      chunks: allChunks,
    },
    null,
    2,
  ),
);

const todo = reqIdxs
  .map((i) => allChunks[i])
  .filter(Boolean)
  .filter((c) => {
    const p = path.join(chunksDir, `part_${String(c.idx).padStart(2, "0")}.mp4`);
    if (!forceOverwrite && fs.existsSync(p) && fs.statSync(p).size > 50_000) {
      console.log(`[resume-skip] part_${String(c.idx).padStart(2, "0")}.mp4 exists (${(fs.statSync(p).size / 1e6).toFixed(2)} MB)`);
      return false;
    }
    return true;
  });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

for (const c of todo) {
  const partName = `part_${String(c.idx).padStart(2, "0")}`;
  const finalPath = path.join(chunksDir, `${partName}.mp4`);
  const tmpPath = path.join(chunksDir, `${partName}.tmp.mp4`);
  const count = c.b - c.a + 1;
  console.log(`\n--- Chunk ${c.idx + 1}/${numChunks} (${partName}: frames ${c.a}..${c.b}, ${count}f) ---`);

  let ok = false;
  for (let attempt = 1; attempt <= 3 && !ok; attempt++) {
    const t0 = Date.now();
    let lastLogged = -1;
    try {
      await renderMedia({
        composition,
        serveUrl,
        inputProps,
        codec: "h264",
        crf,
        pixelFormat: "yuv420p",
        imageFormat: "jpeg",
        jpegQuality,
        scale,
        frameRange: [c.a, c.b],
        outputLocation: tmpPath,
        concurrency,
        muted: true,
        browserExecutable,
        chromiumOptions,
        timeoutInMilliseconds: 240000,
        onProgress: ({ renderedFrames, encodedFrames }) => {
          if (renderedFrames === count || renderedFrames - lastLogged >= 60) {
            lastLogged = renderedFrames;
            const dt = (Date.now() - t0) / 1000;
            const fpsRate = dt > 0 ? renderedFrames / dt : 0;
            console.log(`  ${partName}: rendered ${renderedFrames}/${count}, encoded ${encodedFrames}/${count} (${dt.toFixed(0)}s, ${fpsRate.toFixed(2)} f/s)`);
          }
        },
      });
      fs.renameSync(tmpPath, finalPath);
      console.log(`Done ${partName} in ${((Date.now() - t0) / 1000).toFixed(1)}s (${(fs.statSync(finalPath).size / 1e6).toFixed(2)} MB)`);
      ok = true;
    } catch (err) {
      console.warn(`  [attempt ${attempt}/3 failed for ${partName}]: ${err?.message || err}`);
      if (attempt === 3) throw err;
      await sleep(2500);
    }
  }
  cleanTmpProfiles();
  await sleep(800);
}

console.log(`\nALL REQUESTED CHUNKS COMPLETE! Next step: python scripts/assemble_final.py --mode ${mode}`);
