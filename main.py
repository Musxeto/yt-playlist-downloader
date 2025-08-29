#!/usr/bin/env python3
"""
main.py
Download all videos from a YouTube playlist as MP3 (using yt-dlp) and convert them to WAV (using pydub + ffmpeg).
Usage: python main.py PLAYLIST_URL [--outdir OUTPUT_DIR]
Requires: yt-dlp (Python package), pydub, and system ffmpeg installed and on PATH.
"""

import argparse
import os
import sys
import shutil
from pathlib import Path


def check_dependencies():
    try:
        import yt_dlp  # noqa: F401
    except Exception:
        print("Error: Python package 'yt-dlp' is not installed. Install with: pip install -U yt-dlp", file=sys.stderr)
        sys.exit(1)
    try:
        from pydub import AudioSegment  # noqa: F401
    except Exception:
        print("Error: Python package 'pydub' is not installed. Install with: pip install pydub", file=sys.stderr)
        sys.exit(1)
    # Check ffmpeg executable
    if shutil.which("ffmpeg") is None:
        print("Error: 'ffmpeg' executable not found on PATH. Install ffmpeg with your package manager.", file=sys.stderr)
        sys.exit(1)


def download_playlist_as_mp3(playlist_url: str, outdir: Path):
    """Use yt-dlp library to download playlist audio and convert to mp3.
    Files will be saved using the template: "{playlist_index} - {title}.mp3"
    """
    import yt_dlp

    outdir.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(outdir / "%(playlist_index)s - %(title)s.%(ext)s"),
        "noplaylist": False,
        "ignoreerrors": True,
        "quiet": False,
        "no_warnings": True,
        # extract audio to mp3 using ffmpeg
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        # don't overwrite existing files
        "no_overwrites": False,
        "overwrites": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        print(f"Starting download into: {outdir}")
        ydl.download([playlist_url])


def convert_mp3s_to_wav(outdir: Path):
    """Convert all .mp3 files in outdir to .wav (44.1kHz, stereo, 16-bit PCM)."""
    from pydub import AudioSegment

    mp3_files = sorted(outdir.glob("*.mp3"))
    if not mp3_files:
        print("No mp3 files found to convert.")
        return

    for mp3 in mp3_files:
        wav = mp3.with_suffix('.wav')
        if wav.exists():
            print(f"Skipping conversion, WAV exists: {wav.name}")
            continue
        print(f"Converting: {mp3.name} -> {wav.name}")
        try:
            # Use ffmpeg parameters to ensure 44.1kHz, stereo, 16-bit
            audio = AudioSegment.from_file(mp3)
            audio.export(wav, format="wav", parameters=["-ar", "44100", "-ac", "2", "-sample_fmt", "s16"]) 
        except Exception as e:
            print(f"Failed to convert {mp3.name}: {e}", file=sys.stderr)


def parse_args():
    parser = argparse.ArgumentParser(description="Download a YouTube playlist as MP3 and convert to WAV")
    parser.add_argument("playlist_url", help="YouTube playlist URL")
    parser.add_argument("--outdir", "-o", default="./downloads", help="Output directory (default: ./downloads)")
    return parser.parse_args()


def main():
    args = parse_args()
    playlist_url = args.playlist_url
    outdir = Path(args.outdir).expanduser().resolve()

    check_dependencies()

    download_playlist_as_mp3(playlist_url, outdir)
    # convert_mp3s_to_wav(outdir)

    print(f"Done. Files are in: {outdir}")


if __name__ == "__main__":
    main()
