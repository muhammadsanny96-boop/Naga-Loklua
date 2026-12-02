import { Config } from "@remotion/cli/config";

// Automatically select compatible OpenGL backend:
// - Google Colab / Headless Linux: "swangle" (SwiftShader over ANGLE — reliable WebGL without /dev/dri)
// - Windows / macOS local workstations: "angle" (hardware GPU accelerated)
const isLinux = process.platform === "linux";
const glBackend = (process.env.REMOTION_GL || (isLinux ? "swangle" : "angle")) as
  | "swangle"
  | "swiftshader"
  | "angle"
  | "angle-egl"
  | "egl";

Config.setChromiumOpenGlRenderer(glBackend);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(94);
Config.setOverwriteOutput(true);
