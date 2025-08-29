#!/usr/bin/env bash
# download_playlist.sh
# Usage: ./download_playlist.sh PLAYLIST_URL [OUTPUT_DIR]
# Requires: yt-dlp, ffmpeg

set -euo pipefail
IFS=$'\n\t'

usage() {
  echo "Usage: $0 PLAYLIST_URL [OUTPUT_DIR]"
  echo "Example: $0 https://www.youtube.com/playlist?list=... ./downloads"
  exit 2
}

if [ "$#" -lt 1 ]; then
  usage
fi

PLAYLIST_URL="$1"
OUTDIR="${2:-./downloads}"

# Check dependencies
if ! command -v yt-dlp >/dev/null 2>&1; then
  echo "Error: yt-dlp is not installed. Install it with: pip install -U yt-dlp or your package manager." >&2
  exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "Error: ffmpeg is not installed. Install it with your package manager (e.g. sudo apt install ffmpeg)." >&2
  exit 1
fi

mkdir -p "$OUTDIR"
cd "$OUTDIR"

# Download audio as mp3. Use playlist index to preserve order and avoid name collisions.
# --no-overwrites prevents re-downloading files that already exist
# -x --audio-format mp3 extracts audio and converts to mp3
# -o uses a template including playlist_index and title

yt-dlp --no-overwrites --yes-playlist -x --audio-format mp3 -o "%(playlist_index)s - %(title)s.%(ext)s" "$PLAYLIST_URL"

# Convert any mp3 files to wav if wav doesn't already exist
shopt -s nullglob
for mp3 in ./*.mp3; do
  wav="${mp3%.mp3}.wav"
  if [ -f "$wav" ]; then
    echo "Skipping conversion, WAV exists: $wav"
    continue
  fi
  echo "Converting: $mp3 -> $wav"
  # Convert to 44.1kHz, stereo, 16-bit PCM WAV
  ffmpeg -hide_banner -loglevel error -y -i "$mp3" -ar 44100 -ac 2 -sample_fmt s16 "$wav"
  if [ $? -ne 0 ]; then
    echo "Conversion failed for $mp3" >&2
  fi
done

echo "Done. MP3 and WAV files are in: $(pwd)"
