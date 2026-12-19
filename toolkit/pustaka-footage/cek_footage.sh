#!/bin/bash
# cek_footage.sh : probe every clip in Pustaka Footage/Hook (device VM ffmpeg) and build one contact sheet per category
R="$HOME/mnt/Video Kerja/Pustaka Footage"
OUT="$R/_tools/cek"; mkdir -p "$OUT"
echo "file|w|h|dur|fps|codec|mb" > "$OUT/probe.txt"
for f in "$R"/Hook/*/*.mp4; do
  p=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=nw=1:nk=0 "$f" 2>/dev/null | tr '\n' ' ')
  w=$(echo "$p" | grep -o 'width=[0-9]*' | cut -d= -f2); h=$(echo "$p" | grep -o 'height=[0-9]*' | cut -d= -f2)
  d=$(echo "$p" | grep -o 'duration=[0-9.]*' | head -1 | cut -d= -f2); fr=$(echo "$p" | grep -o 'r_frame_rate=[0-9/]*' | cut -d= -f2)
  c=$(echo "$p" | grep -o 'codec_name=[a-z0-9]*' | cut -d= -f2); s=$(echo "$p" | grep -o 'size=[0-9]*' | cut -d= -f2)
  echo "$(basename "$f")|$w|$h|${d%.*}|$fr|$c|$((s/1048576))" >> "$OUT/probe.txt"
done
# contact sheet per category: one frame at 40% of each clip, scaled to 200x356 (vertical) or 356x200 padded into 200x356
for d in "$R"/Hook/*/; do
  cat=$(basename "$d"); tmp="$OUT/tmp_$cat"; mkdir -p "$tmp"; i=0
  for f in "$d"*.mp4; do
    i=$((i+1)); du=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); t=$(awk -v d="$du" 'BEGIN{printf "%.2f", d*0.4}')
    ffmpeg -v error -y -ss "$t" -i "$f" -frames:v 1 -vf "scale=200:356:force_original_aspect_ratio=decrease,pad=200:356:(ow-iw)/2:(oh-ih)/2:color=0x222222,drawtext=text='$i':x=6:y=6:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6" "$tmp/$(printf %02d $i).jpg"
  done
  n=$(ls "$tmp"/*.jpg 2>/dev/null | wc -l); [ "$n" -eq 0 ] && continue
  ffmpeg -v error -y -pattern_type glob -i "$tmp/*.jpg" -vf "tile=${n}x1:padding=4:color=black" -frames:v 1 "$OUT/sheet_$cat.jpg"
done
wc -l "$OUT/probe.txt"; ls "$OUT"
