# PY=<venv>/bin/python bash lam.sh <thư mục tạm> <ra.mp4>   bản đẹp: thêm WIDTH=1920 CRF=18
set -e; mkdir -p "$1"; OUT=$1 node render.js; ${PY:-python3} audio.py "$1" "$1/am.wav"
ffmpeg -v error -y -framerate 30 -i "$1/f%05d.jpg" -i "$1/am.wav" -c:v libx264 -preset medium -crf ${CRF:-21} -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
