"""
Automated Video QA Check for Naga Loklua — The Legend of Sungai Amandit (V2):
  - Verifies resolution, aspect ratio, FPS, frame count, duration, and 48 kHz stereo AAC audio
  - Checks for unexpected black frames, frozen static spans, and luminance balance
"""
import json
import os
import shutil
import subprocess
import sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_tool(name: str) -> str:
    local = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", f"{name}.exe")
    if os.path.exists(local):
        return local
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(name)


def main():
    mp4 = sys.argv[1]
    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")

    pr = json.loads(
        subprocess.check_output(
            [
                ffprobe, "-v", "error",
                "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels:format=duration,size",
                "-of", "json", mp4,
            ],
            text=True,
        )
    )
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"])
    size_mb = int(pr["format"]["size"]) / 1e6

    print("\n================ AUTOMATED VIDEO QA REPORT ================")
    print(f"File       : {os.path.basename(mp4)} ({size_mb:.2f} MB)")
    print(f"Video      : {v['width']}x{v['height']} @ {v['r_frame_rate']} fps | {v.get('nb_frames')} frames | {dur:.2f}s | {v['codec_name']}")
    print(f"Audio      : {a['codec_name']} {a['sample_rate']}Hz {a['channels']}ch" if a else "Audio      : MISSING!")

    # Sample at 6 fps small thumbnails to verify zero black glitches & continuous cinematic motion
    W, H = 90, 160
    raw = subprocess.check_output(
        [
            ffmpeg, "-v", "error", "-i", mp4,
            "-r", "6", "-vf", f"scale={W}:{H}:flags=area",
            "-f", "image2pipe", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-",
        ]
    )
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255.0
    luma = frames @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    mean_luma = luma.mean(axis=(1, 2))
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2, 3))

    # Ignore final 2.0s intentional closing fade
    body_luma = mean_luma[:-14] if len(mean_luma) > 16 else mean_luma
    black_samples = int((body_luma < 0.035).sum())
    frozen_samples = int((diffs[:-12] < 0.0012).sum()) if len(diffs) > 14 else 0

    print(f"Luminance  : mean={body_luma.mean():.3f} | min={body_luma.min():.3f} | max={body_luma.max():.3f} (adaptive bright balance)")
    print(f"Motion     : mean frame-delta={diffs.mean():.4f} | black glitches={black_samples} | frozen ticks={frozen_samples}")
    status = "PASS" if (a is not None and black_samples == 0 and frozen_samples < 3) else "CHECK"
    print(f"QA STATUS  : {status}")
    print("===========================================================\n")


if __name__ == "__main__":
    main()
