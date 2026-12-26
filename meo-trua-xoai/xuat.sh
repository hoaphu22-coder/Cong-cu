cd /tmp/claude-0/s/377779721544/scratchpad/meo
# tiếng cắt cùng chỗ với hình: 1-54, 71-144, 149-230
ffmpeg -v error -y -framerate 24 -i g/%03d.png -i ../Meo_ngu_trua_trai_xoai.mp4 -filter_complex "[1:a]asplit=3[a][b][c];[a]atrim=0:2.5,asetpts=N/SR/TB[a1];[b]atrim=2.917:6.03,asetpts=N/SR/TB[b1];[c]atrim=6.167:9.583,asetpts=N/SR/TB[c1];[a1][b1]acrossfade=d=0.25[x];[x][c1]acrossfade=d=0.03,afade=t=out:st=8.5:d=0.25,loudnorm=I=-14:TP=-1.5:LRA=11,apad[y]" -map 0:v -map "[y]" -t 8.75 -ar 44100 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart ../Meo_ngu_trua_ban_thu.mp4
