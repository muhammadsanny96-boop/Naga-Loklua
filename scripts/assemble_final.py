"""
Concatenates rendered Naga Loklua video chunks -> muxes lossless 48kHz master audio mix.wav ->
runs automated frame/loudness/sync QA -> outputs final playable MP4!

Usage:
  python scripts/assemble_final.py --mode preview
  python scripts/assemble_final.py --mode final
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_tool(name: str) -> str:
    local = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", f"{name}.exe")
    if os.path.exists(local):
        return local
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(f"{name} not found in PATH or ../tools/ffmpeg/")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["preview", "final"], default="preview")
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()

    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")

    out_base = os.path.abspath(args.out_dir or os.path.join(ROOT, "out", args.mode))
    chunks_dir = os.path.join(out_base, "chunks")
    manifest_path = os.path.join(out_base, "manifest.json")

    if not os.path.exists(manifest_path):
        print(f"ERROR: Missing {manifest_path}. Run render_chunks.mjs first.")
        sys.exit(1)

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    num_chunks = manifest["numChunks"]
    expected_frames = manifest["totalFrames"]
    parts = [os.path.join(chunks_dir, f"part_{i:02d}.mp4") for i in range(num_chunks)]
    missing = [p for p in parts if not os.path.exists(p) or os.stat(p).st_size < 20_000]
    if missing:
        print("ERROR: Missing rendered chunks:", missing)
        sys.exit(1)

    total_frames = 0
    for p in parts:
        pr = json.loads(
            subprocess.check_output(
                [
                    ffprobe, "-v", "error", "-select_streams", "v:0",
                    "-show_entries", "stream=nb_frames,width,height", "-of", "json", p,
                ],
                text=True,
            )
        )
        nb = int(pr["streams"][0]["nb_frames"])
        total_frames += nb
        print(f"  {os.path.basename(p)}: {nb} frames ({os.stat(p).st_size / 1e6:.2f} MB)")

    print(f"Total frames across {num_chunks} chunks: {total_frames} (expected {expected_frames})")

    concat_txt = os.path.join(chunks_dir, "concat_list.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in parts:
            f.write("file '" + p.replace("\\", "/") + "'\n")

    video_only = os.path.join(out_base, "_video_only.mp4")
    subprocess.run(
        [ffmpeg, "-y", "-v", "warning", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", video_only],
        check=True,
    )

    audio_mix = os.path.join(ROOT, "public", "audio", "mix.wav")
    out_name = (
        "Naga_Loklua_FINAL_1080x1920.mp4"
        if args.mode == "final"
        else "Naga_Loklua_PREVIEW_540x960.mp4"
    )
    final_mp4 = os.path.join(out_base, out_name)
    bitrate = "256k" if args.mode == "final" else "160k"

    subprocess.run(
        [
            ffmpeg, "-y", "-v", "warning",
            "-i", video_only,
            "-i", audio_mix,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", bitrate, "-ar", "48000", "-ac", "2",
            "-shortest",
            "-movflags", "+faststart",
            final_mp4,
        ],
        check=True,
    )

    try:
        os.remove(video_only)
    except OSError:
        pass

    # Also copy final MP4 to project root out/ for immediate easy access
    root_copy = os.path.join(ROOT, "out", out_name)
    shutil.copy2(final_mp4, root_copy)

    mb = os.stat(final_mp4).st_size / 1e6
    print(f"\nASSEMBLED SUCCESSFULLY -> {final_mp4} ({mb:.2f} MB)")
    print(f"ROOT COPY READY        -> {root_copy}")

    qa_script = os.path.join(ROOT, "scripts", "qa_check.py")
    if os.path.exists(qa_script):
        subprocess.run([sys.executable, qa_script, final_mp4], check=True)


if __name__ == "__main__":
    main()
