#!/usr/bin/env python3
"""
open-edit-kit: Lightweight CLI media and asset editing toolkit.
"""

import argparse
import subprocess
import sys
from pathlib import Path
from PIL import Image


def batch_resize(input_dir: str, width: int, fmt: str, quality: int) -> None:
    src = Path(input_dir)
    if not src.exists():
        print(f"Error: Directory '{input_dir}' not found.", file=sys.stderr)
        sys.exit(1)

    out_dir = src / "edited_output"
    out_dir.mkdir(exist_ok=True)
    supported = {".png", ".jpg", ".jpeg", ".webp"}

    count = 0
    for file_path in src.iterdir():
        if file_path.suffix.lower() in supported:
            with Image.open(file_path) as img:
                ratio = width / float(img.width)
                new_height = int(float(img.height) * ratio)
                resized = img.resize((width, new_height), Image.Resampling.LANCZOS)

                if fmt.lower() in {"jpg", "jpeg"} and resized.mode in {"RGBA", "P"}:
                    resized = resized.convert("RGB")

                out_file = out_dir / f"{file_path.stem}.{fmt.lower()}"
                resized.save(out_file, quality=quality, optimize=True)
                count += 1
                print(f"[OK] {file_path.name} -> {out_file.name}")

    print(f"Completed: {count} assets processed in '{out_dir}'.")


def trim_video(input_file: str, start: str, end: str, output_file: str) -> None:
    cmd = [
        "ffmpeg", "-y", "-i", input_file,
        "-ss", start, "-to", end,
        "-c:v", "libx264", "-crf", "23", "-preset", "fast",
        "-c:a", "aac", "-b:a", "128k",
        output_file
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Trimmed video saved to '{output_file}'.")


def extract_audio(input_file: str, output_file: str) -> None:
    cmd = [
        "ffmpeg", "-y", "-i", input_file,
        "-vn", "-acodec", "libmp3lame", "-q:a", "2",
        output_file
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Audio extracted to '{output_file}'.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="open-edit-kit",
        description="Lightweight CLI toolkit for media and asset workflows."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_resize = subparsers.add_parser("resize", help="Batch resize and convert images")
    p_resize.add_argument("input_dir", help="Folder containing source images")
    p_resize.add_argument("--width", type=int, default=1280, help="Target width in pixels")
    p_resize.add_argument("--format", default="webp", help="Output format (webp, jpg, png)")
    p_resize.add_argument("--quality", type=int, default=85, help="Compression quality (1-100)")

    p_trim = subparsers.add_parser("trim", help="Trim and compress video")
    p_trim.add_argument("input_file", help="Source video file")
    p_trim.add_argument("--start", required=True, help="Start timestamp (HH:MM:SS)")
    p_trim.add_argument("--end", required=True, help="End timestamp (HH:MM:SS)")
    p_trim.add_argument("--output", default="output.mp4", help="Output video filename")

    p_audio = subparsers.add_parser("extract-audio", help="Extract audio track from video")
    p_audio.add_argument("input_file", help="Source video file")
    p_audio.add_argument("--output", default="audio.mp3", help="Output audio filename")

    args = parser.parse_args()

    if args.command == "resize":
        batch_resize(args.input_dir, args.width, args.format, args.quality)
    elif args.command == "trim":
        trim_video(args.input_file, args.start, args.end, args.output)
    elif args.command == "extract-audio":
        extract_audio(args.input_file, args.output)


if __name__ == "__main__":
    main()
