#!/usr/bin/env bash
# Run from the project root with ffmpeg and the Python environment on PATH.
set -euo pipefail
mkdir -p cache
if [[ "${REMIX:-0}" != "1" ]]; then
  RES=2 SHUTTER=1 AA=2 FPS=30 CRF=15 OUT=cache/motion.mp4 python film/direct.py
  python film/score.py
fi
ffmpeg -hide_banner -loglevel error -y -i cache/motion.mp4 -i cache/score.wav \
  -map 0:v -map 1:a -c:v copy -af 'loudnorm=I=-14:TP=-1.5:LRA=10:measured_I=-17.33:measured_TP=-3.12:measured_LRA=2.90:measured_thresh=-27.48:offset=-0.12:linear=false' \
  -ar 48000 -ac 2 -c:a aac -b:a 320k -metadata title="Caldera — One scene, 24 materials" -movflags +faststart Caldera-4K.mp4
ffmpeg -hide_banner -loglevel error -y -i Caldera-4K.mp4 -c:a copy -vf scale=1920:1080:flags=lanczos \
  -c:v libx264 -crf 16 -preset fast -threads 6 -pix_fmt yuv420p -movflags +faststart Caldera-1080p.mp4
