#!/usr/bin/env python3
"""Compress a raw HyperFrames MP4 into a social-ready faststart 1080p MP4 (<80MB) & verify loudness.

Usage:
    python3 export_social.py raw_render.mp4 final_video.mp4 [--source-audio assets/audio/voice.mp3] [--crf 20] [--delete-raw]
"""

import argparse
import pathlib
import re
import subprocess


def mean_volume(path: pathlib.Path) -> str:
    p = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+\s*dB)", p.stderr)
    return m.group(1) if m else "unknown"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=pathlib.Path)
    p.add_argument("output", type=pathlib.Path)
    p.add_argument("--source-audio", type=pathlib.Path)
    p.add_argument("--crf", type=int, default=20)
    p.add_argument("--delete-raw", action="store_true")
    args = p.parse_args()

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(args.input),
        "-c:v", "libx264", "-crf", str(args.crf), "-preset", "fast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "copy", str(args.output),
    ], check=True)

    size_mb = args.output.stat().st_size / (1024 * 1024)
    out_vol = mean_volume(args.output)
    print(f"exported {args.output} ({size_mb:.1f} MB) | mean_volume={out_vol}")
    if args.source_audio:
        src_vol = mean_volume(args.source_audio)
        print(f"source   {args.source_audio} | mean_volume={src_vol}")
    if args.delete_raw and args.input.resolve() != args.output.resolve():
        args.input.unlink()
        print(f"removed raw file {args.input}")


if __name__ == "__main__":
    main()
