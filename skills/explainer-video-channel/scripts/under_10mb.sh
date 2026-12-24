#!/usr/bin/env bash
# Two-pass H.264 copy that stays under a size target (default 9.3 MB, for upload tools capped at 10 MB),
# keeping the resolution and AAC 128k audio.
# Usage: bash under_10mb.sh <in.mp4> <out.mp4> [target_MB=9.3]
# Uses $FFMPEG_PATH if set, otherwise ffmpeg on PATH (ffprobe is not required).
set -euo pipefail
if [ $# -lt 2 ]; then sed -n '2,5p' "$0"; exit 1; fi
FF="${FFMPEG_PATH:-ffmpeg}"
IN="$1"; OUT="$2"; TARGET="${3:-9.3}"
mkdir -p "$(dirname "$OUT")"
DUR=$( ("$FF" -i "$IN" 2>&1 || true) | sed -n 's/.*Duration: \([0-9:.]*\).*/\1/p' | awk -F: '{print $1*3600+$2*60+$3}')
VB=$(awk -v d="$DUR" -v t="$TARGET" 'BEGIN{printf "%d", t*8192/d - 128}')
if [ "$VB" -lt 300 ]; then echo "video too long for ${TARGET} MB (would be ${VB} kbps)"; exit 1; fi
LOG="$(dirname "$OUT")/x264pass-$$"
"$FF" -y -loglevel error -i "$IN" -c:v libx264 -preset slow -b:v "${VB}k" -pass 1 -passlogfile "$LOG" -an -f null -
"$FF" -y -loglevel error -i "$IN" -c:v libx264 -preset slow -b:v "${VB}k" -maxrate "$((VB*2))k" -bufsize "$((VB*2))k" \
  -pass 2 -passlogfile "$LOG" -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT"
rm -f "$LOG"*
SIZE=$(wc -c < "$OUT" | tr -d ' ')
echo "$OUT  ${SIZE} bytes  ${DUR}s  video ${VB}k"
