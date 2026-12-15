#!/usr/bin/env python3
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

def run(source, plan, out, check):
    for binary in ("ffmpeg", "ffprobe"):
        if shutil.which(binary) is None:
            raise ValueError(f"{binary} is not installed")
    if not source.is_file() or not plan.is_file():
        raise ValueError("Use an existing local source and JSON plan")
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
        "-of", "json", str(source.resolve())], text=True)
    meta = json.loads(raw)
    if not any(s.get("codec_type") == "video" for s in meta.get("streams", [])):
        raise ValueError("Source has no video stream")
    duration = float(meta["format"]["duration"])
    data = json.loads(plan.read_text(encoding="utf-8"))
    edits = data.get("clips") if isinstance(data, dict) else None
    if not isinstance(edits, list) or not edits:
        raise ValueError("Plan must contain a non-empty clips list")
    jobs = []
    ids = set()
    for e in edits:
        if not isinstance(e, dict):
            raise ValueError("Each clip must be an object")
        name = e.get("id")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", name):
            raise ValueError("Clip ID must use 1–80 letters, digits, underscores or hyphens")
        if name.casefold() in ids:
            raise ValueError(f"Duplicate clip ID: {name}")
        ids.add(name.casefold())
        marks = [e.get(k) for k in ("start", "hook", "payoff", "end")]
        if any(type(x) not in (int, float) or not math.isfinite(x) for x in marks):
            raise ValueError(f"{name}: timestamps must be finite numeric seconds")
        start, hook, payoff, end = marks
        if not (0 <= start <= hook <= payoff <= end <= duration + 0.001 and end - start >= 0.1):
            raise ValueError(f"{name}: require 0 <= start <= hook <= payoff <= end <= source duration and a clip at least 0.1 s")
        fmt = e.get("format", "source")
        filters = {
            "source": "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "vertical": "scale=w=1080:h=1920:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
        }
        if fmt not in filters:
            raise ValueError(f"{name}: use source or vertical")
        target = out / f"{name}.mp4"
        if target.exists() or target.is_symlink() or target.resolve() == source.resolve():
            raise ValueError(f"{name}: output already exists; choose a different --out or ID")
        jobs.append((target, start, end, filters[fmt]))
    if not check:
        out.mkdir(parents=True, exist_ok=True)
    for target, start, end, vf in jobs:
        print(f"{target.name}: {start:.3f} to {end:.3f}s", flush=True)
        if not check:
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-ss", str(start),
                "-i", str(source.resolve()), "-t", str(end - start),
                "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf,
                "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1",
                "-movflags", "+faststart", str(target.resolve())], check=True)

def main():
    p = argparse.ArgumentParser(description="Render timestamped excerpts from an authorized local recording")
    p.add_argument("source", type=Path)
    p.add_argument("plan", type=Path)
    p.add_argument("--out", type=Path, default=Path("review_clips"))
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    try:
        run(a.source, a.plan, a.out, a.check)
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
