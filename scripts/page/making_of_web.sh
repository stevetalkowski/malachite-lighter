#!/bin/zsh
# The five-minute video for the web, in three versions: Apple devices (HEVC, 10 bits), other browsers (AV1, 10 bits), anything else (H.264, 1280 x 720).
#   zsh scripts/page/making_of_web.sh encode [chapter ...]        encodes the chapters (all of them, or only the ones that changed)
#   zsh scripts/page/making_of_web.sh join <sound file>           puts them together with the music
cd "${0:A:h}/../.."; P=making_of/parts5; W=making_of/parts5_web; O=github_page/media; mkdir -p $W/{hevc,av1,h264}; C=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -map_metadata -1)
one() { case $1 in
  hevc) ffmpeg -nostdin -v error -y -i $P/$2.mp4 -c:v libx265 -preset medium -crf ${CRF:-23} -pix_fmt yuv420p10le -x265-params log-level=none:aq-mode=3:sao=0:psy-rd=2:rskip=0:pools=4 -tag:v hvc1 $C $W/hevc/$2.mp4;;
  av1)  ffmpeg -nostdin -v error -y -i $P/$2.mp4 -c:v libsvtav1 -preset 6 -crf ${CRF:-32} -pix_fmt yuv420p10le -svtav1-params film-grain=6:film-grain-denoise=0:tune=0:lp=4 $C $W/av1/$2.mp4 2>/dev/null;;
  h264) ffmpeg -nostdin -v error -y -i $P/$2.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf ${CRF:-21} -pix_fmt yuv420p -profile:v high -x264-params aq-mode=3:aq-strength=1.0:deblock=-1,-1:threads=4 $C $W/h264/$2.mp4;;
  esac || echo "FAILED $1 $2"; }
if [[ $1 == one ]]; then one $2 $3; fi
if [[ $1 == encode ]]; then shift; N=($@); (( $#N )) || N=({00..18}); for v in ${=V:-hevc av1 h264}; do for n in $N; do echo one $v $n; done; done | xargs -P ${JOBS:-5} -n 3 zsh scripts/page/making_of_web.sh; for v in hevc av1 h264; do echo $v $(ls $W/$v | wc -l) chapters $(( $(cat $W/$v/*.mp4 | wc -c)/1e6 )) MB; done; fi
if [[ $1 == join ]]; then for v in hevc av1 h264; do L=$(mktemp); for n in {00..18}; do echo "file '$PWD/$W/$v/$n.mp4'" >> $L; done; T=(); [[ $v == hevc ]] && T=(-tag:v hvc1); ffmpeg -nostdin -v error -y -f concat -safe 0 -i $L -i $2 -map 0:v -map 1:a -c:v copy -c:a aac_at -b:a 160k -map_metadata -1 $T -movflags +faststart $O/making_of_$v.mp4; rm $L; echo $v $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O/making_of_$v.mp4); done; fi
