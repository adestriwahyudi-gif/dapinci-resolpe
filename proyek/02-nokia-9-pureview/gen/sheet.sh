# sheet.sh file.mp4 -> tes/sheet.jpg (8 frames)
cd "$(dirname "$0")/../tes"; f=$1
n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f)
sel=$(python3 -c "n=$n;print('+'.join('eq(n\\\\,%d)'%int(i*(n-1)/7) for i in range(8)))")
ffmpeg -v error -y -i $f -vf "select='$sel',scale=240:-1,tile=8x1" -frames:v 1 sheet.jpg && echo "ok $n"
