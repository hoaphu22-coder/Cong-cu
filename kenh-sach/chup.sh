# bash chup.sh <thư mục tạm> <ảnh lưới>   chụp hai khung mỗi câu, ghép lưới
rm -f "$1"/still-*.jpg; T=$(python3 -c "
import json
for m in json.load(open('moc.json')):
    for k in (.35,.95): print(round(m['tu']+(m['den']-m['tu'])*k,2),end=' ')")
OUT=$1 SUB=4 timeout 100 node render.js ${3:-$T} && ffmpeg -v error -y -pattern_type glob -i "$1/still-*.jpg" -vf scale=640:-1,tile=3x5 -frames:v 1 "$2"
