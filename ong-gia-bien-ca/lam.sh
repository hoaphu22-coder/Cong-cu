#!/bin/bash
# bash lam.sh <thư mục tạm> <ra.mp4>   (WIDTH=1080 CRF=18 cho bản đẹp; PY=python có numpy)
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; rm -f "$1"/f*.jpg
OUT="$1" node render.js; ${PY:-python3} audio.py "$1/info.json" giong.wav "$1/tron.wav"
ffmpeg -v error -y -framerate 30 -i "$1/f%05d.jpg" -i "$1/tron.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset fast -crf ${CRF:-23} -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$2"
