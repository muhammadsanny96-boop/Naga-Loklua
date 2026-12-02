/**
 * Renders 12 keyframe inspection stills across all 10 V2 scenes for Phase 8 Visual QA.
 * Usage: node scripts/render_stills.mjs [--scale 0.5]
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const scaleArgIdx = process.argv.indexOf("--scale");
const scale = scaleArgIdx >= 0 ? Number(process.argv[scaleArgIdx + 1]) : 0.5;
const outDir = path.join(ROOT, "out", "stills");
fs.mkdirSync(outDir, { recursive: true });

const timing = JSON.parse(fs.readFileSync(path.join(ROOT, "public", "audio", "timing.json"), "utf8"));
const remotionTmp = path.join(ROOT, ".tmp", "remotion-tmp");
fs.mkdirSync(remotionTmp, { recursive: true });
process.env.REMOTION_TMP = remotionTmp;
process.env.TEMP = remotionTmp;
process.env.TMP = remotionTmp;

const { bundle } = await import("@remotion/bundler");
const { openBrowser, renderStill, selectComposition } = await import("@remotion/renderer");

const isLinux = process.platform === "linux";
const glBackend = process.env.REMOTION_GL || (isLinux ? "swangle" : "angle");
const chromiumOptions = { gl: glBackend };
const winChrome = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const browserExecutable = !isLinux && fs.existsSync(winChrome) ? winChrome : undefined;

const bundleDir = path.join(ROOT, ".tmp", "bundle-persistent");
fs.rmSync(bundleDir, { recursive: true, force: true });
const serveUrl = await bundle({
  entryPoint: path.join(ROOT, "src", "index.ts"),
  publicDir: path.join(ROOT, "public"),
  outDir: bundleDir,
});

let puppeteerInstance = await openBrowser("chrome", { browserExecutable, chromiumOptions });

try {
  const composition = await selectComposition({
    serveUrl,
    id: "NagaLokluaFinal",
    inputProps: { fxDetail: 1.0, muted: true },
    puppeteerInstance,
    chromiumOptions,
  });

  const sc = Object.fromEntries(timing.scenes.map((s) => [s.id, s]));
  const picks = [
    { name: "01a_baarak_opening_parade", frame: sc[1].startFrame + Math.round(sc[1].durationFrames * 0.34) },
    { name: "01b_baarak_opening_title", frame: sc[1].startFrame + Math.round(sc[1].durationFrames * 0.78) },
    { name: "02a_flashback_amandit_dragon", frame: sc[2].startFrame + Math.round(sc[2].durationFrames * 0.16) },
    { name: "02b_tepian_amandit_couple", frame: sc[2].startFrame + Math.round(sc[2].durationFrames * 0.68) },
    { name: "03a_dua_telur_couple", frame: sc[3].startFrame + Math.round(sc[3].durationFrames * 0.24) },
    { name: "03b_dua_telur_macro3d", frame: sc[3].startFrame + Math.round(sc[3].durationFrames * 0.68) },
    { name: "04_rumah_panggung_interior", frame: sc[4].startFrame + Math.round(sc[4].durationFrames * 0.50) },
    { name: "05a_transformasi_sisik", frame: sc[5].startFrame + Math.round(sc[5].durationFrames * 0.30) },
    { name: "05b_naga_jebol_rumah", frame: sc[5].startFrame + Math.round(sc[5].durationFrames * 0.72) },
    { name: "07_sumpah_dua_darah", frame: sc[7].startFrame + Math.round(sc[7].durationFrames * 0.58) },
    { name: "08_pertarungan_badai_clash", frame: sc[8].startFrame + Math.round(sc[8].durationFrames * 0.705) },
    { name: "09_takdir_darah_merah", frame: sc[9].startFrame + Math.round(sc[9].durationFrames * 0.74) },
    { name: "10_fajar_kepergian", frame: sc[10].startFrame + Math.round(sc[10].durationFrames * 0.52) },
    { name: "11a_baarak_closing_parade", frame: sc[11].startFrame + Math.round(sc[11].durationFrames * 0.38) },
    { name: "11b_baarak_closing_spirit_title", frame: sc[11].startFrame + Math.round(sc[11].durationFrames * 0.76) },
  ];

  const filterArgIdx = process.argv.indexOf("--only");
  const filterTokens = filterArgIdx >= 0 ? process.argv[filterArgIdx + 1].split(",") : null;
  const activePicks = filterTokens ? picks.filter((p) => filterTokens.some((t) => p.name.includes(t))) : picks;

  let renderedInBrowser = 0;
  for (const pk of activePicks) {
    if (renderedInBrowser >= 2) {
      await puppeteerInstance.close({ silent: true });
      puppeteerInstance = await openBrowser("chrome", { browserExecutable, chromiumOptions });
      renderedInBrowser = 0;
    }
    const outPath = path.join(outDir, `${pk.name}.jpg`);
    let ok = false;
    for (let attempt = 1; attempt <= 2 && !ok; attempt++) {
      try {
        await renderStill({
          composition,
          serveUrl,
          frame: pk.frame,
          output: outPath,
          imageFormat: "jpeg",
          jpegQuality: 92,
          scale,
          inputProps: { fxDetail: 1.0, muted: true },
          puppeteerInstance,
          chromiumOptions,
          timeoutInMilliseconds: 35000,
        });
        ok = true;
      } catch (err) {
        console.warn(`Retry ${attempt} for ${pk.name}: ${err?.message || err}`);
        await puppeteerInstance.close({ silent: true }).catch(() => {});
        puppeteerInstance = await openBrowser("chrome", { browserExecutable, chromiumOptions });
        renderedInBrowser = 0;
        if (attempt === 2) throw err;
      }
    }
    renderedInBrowser += 1;
    console.log(`Rendered V2 still -> ${pk.name}.jpg (frame ${pk.frame})`);
  }
  console.log(`All ${activePicks.length} V2 stills saved in ${outDir}`);
} finally {
  await puppeteerInstance.close({ silent: true });
  fs.rmSync(remotionTmp, { recursive: true, force: true });
}
