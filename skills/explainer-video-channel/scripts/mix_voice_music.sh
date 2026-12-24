#!/usr/bin/env bash
# Mix narration and music: music ducked under the voice (sidechain), optional voice effect, then two-pass
# loudness normalisation to -14 LUFS integrated / -1.5 dBTP (good for YouTube and TikTok).
#
# Usage: bash mix_voice_music.sh <voice.wav|mp3> <music.wav> <out.m4a> [music_volume=0.6] [voice_filter]
#   voice_filter example (eerie narrator): "aecho=0.8:0.6:55|130:0.18|0.10,highpass=f=60"
# Build voice.wav first with build_timeline.py (every beat placed at its start time).
# Uses $FFMPEG_PATH if set, otherwise ffmpeg on PATH.
set -euo pipefail
if [ $# -lt 3 ]; then sed -n '2,8p' "$0"; exit 1; fi
FF="${FFMPEG_PATH:-ffmpeg}"
VOICE="$1"; MUSIC="$2"; OUT="$3"; VOL="${4:-0.6}"; VFX="${5:-anull}"
TMP="${OUT%.*}.premix.wav"

# 1. duck and mix
"$FF" -y -loglevel error -i "$VOICE" -i "$MUSIC" -filter_complex \
"[0:a]aresample=44100,aformat=channel_layouts=stereo,${VFX},asplit=2[voice][key];\
[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=${VOL}[mus];\
[mus][key]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=600[duck];\
[voice][duck]amix=inputs=2:normalize=0:duration=longest[mx]" \
  -map "[mx]" -c:a pcm_s16le "$TMP"

# 2. measure, then normalise with the measured values (more accurate than one pass, esp. on short clips)
J=$( ("$FF" -hide_banner -i "$TMP" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 || true) | sed -n '/^{/,/^}/p')
get() { echo "$J" | sed -n "s/.*\"$1\" : \"\([^\"]*\)\".*/\1/p"; }
"$FF" -y -loglevel error -i "$TMP" -af \
"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=48000" \
  -c:a aac -b:a 192k "$OUT"
rm -f "$TMP"

echo "mixed -> $OUT"
("$FF" -hide_banner -i "$OUT" -af ebur128 -f null - 2>&1 || true) | grep -E "^\s+(I|Peak):" | tail -2
