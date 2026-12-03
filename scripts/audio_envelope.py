#!/usr/bin/env python3
"""Extract a true 50ms RMS audio envelope (44.1kHz-resampled to avoid 24kHz drift).

Usage:
    python3 audio_envelope.py <audio_file> --out tools/work/rms50.json [--ascii]
"""

import argparse
import json
import pathlib
import re
import subprocess
import tempfile


def probe_audio(audio_path: pathlib.Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=sample_rate,channels",
        "-of", "json", str(audio_path),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True))
    stream = data["streams"][0]
    return {
        "duration": float(data["format"]["duration"]),
        "sample_rate": int(stream["sample_rate"]),
        "channels": int(stream["channels"]),
    }


def extract_rms50(audio_path: pathlib.Path) -> list[float]:
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
        tmp = pathlib.Path(tf.name)
    try:
        af = (
            "aresample=44100,aformat=channel_layouts=mono,"
            "asetnsamples=2205,astats=metadata=1:reset=1,"
            f"ametadata=print:key=lavfi.astats.Overall.RMS_level:file={tmp}"
        )
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", str(audio_path), "-af", af, "-f", "null", "-"],
            check=True,
        )
        vals = [
            float(x) if x != "-inf" else -120.0
            for x in re.findall(r"RMS_level=(\S+)", tmp.read_text(encoding="utf-8"))
        ]
        return vals
    finally:
        tmp.unlink(missing_ok=True)


def print_ascii(vals: list[float], step_sec: int = 2) -> None:
    ramp = " .:-=+*#%@"
    frames_per_step = step_sec * 20
    for i in range(0, len(vals), frames_per_step):
        chunk = vals[i : i + frames_per_step]
        bar = "".join(ramp[max(0, min(9, int((db + 55) / 5)))] for db in chunk)
        print(f"{i * 0.05:06.1f}s |{bar}|")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audio", type=pathlib.Path)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--ascii", action="store_true", help="Print 50ms RMS waveform strip")
    args = p.parse_args()

    meta = probe_audio(args.audio)
    vals = extract_rms50(args.audio)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(vals), encoding="utf-8")

    print(
        f"audio={args.audio.name} duration={meta['duration']:.2f}s "
        f"sr={meta['sample_rate']}Hz ch={meta['channels']} "
        f"rms_frames={len(vals)} ({len(vals) * 0.05:.2f}s)"
    )
    if args.ascii:
        print_ascii(vals)


if __name__ == "__main__":
    main()
