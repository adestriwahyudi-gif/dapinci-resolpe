# check.sh N  -> loudness + contact sheet of preview_adegan/adeganNN.mp4 (8 frames)
cd "$(dirname "$0")/../preview_adegan"; f=$(printf "adegan%02d" $1)
ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 $f.mp4
ffmpeg -hide_banner -i $f.mp4 -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep "I:"
n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f.mp4)
sel=$(python3 -c "n=$n;print('+'.join('eq(n\\\\,%d)'%int(i*(n-1)/7) for i in range(8)))")
ffmpeg -v error -y -i $f.mp4 -vf "select='$sel',scale=240:-1,tile=8x1" -frames:v 1 ../tes/${f}_cek.jpg
ffmpeg -v error -y -i $f.mp4 -vf "select='$(python3 -c "n=$n;print('+'.join('eq(n\\\\,%d)'%int(i*(n-1)/3) for i in range(4)))")',scale=270:-1,tile=4x1" -frames:v 1 ${f}_cuplikan.jpg
echo frames $n
