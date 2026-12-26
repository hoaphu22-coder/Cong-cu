#!/bin/bash
# xuat.sh <tạm> <ra.mp4>: khung hình, tiếng, ghép. Tạm phải có giong.wav.
set -e; cd "$(dirname "$0")"; T=$1; OUT=$T node render.js; ${PY:-python3} audio.py $T/info.json $T/giong.wav $T/am.wav
ffmpeg -v error -y -framerate 30 -i $T/f%05d.jpg -i $T/am.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $2
