#!/bin/zsh
# Puts the chapters of the making-of together and lays a soundtrack under it, without encoding the picture again (a few seconds):
#   zsh scripts/join_making_of.sh five 3                       the five-minute cut with Avenue Montaigne
#   zsh scripts/join_making_of.sh long 3                       the first version of 8:14; 1 Salon, 2 Atelier, 3 Avenue Montaigne, 4 Embers
#   zsh scripts/join_making_of.sh five 3 ~/Desktop/phone.mp4   also makes the small copy for the phone (1280 x 720)
set -e; cd "$(dirname "$0")/.."; TAG=hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1; W=${1:-five}
if [ $W = five ]; then P=parts5; S=soundtracks/five; O=renders/vintage_lighter_making_of.mp4; else P=parts; S=soundtracks/full; O=renders/vintage_lighter_making_of_long.mp4; fi
M=($S/${2:-3}_*.m4a); L=$(mktemp); Q=$(mktemp); for n in {00..18}; do echo "file '$PWD/making_of/$P/$n.mp4'" >> $L; echo "file '$PWD/making_of/${P}_phone/$n.mp4'" >> $Q; done
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $L -i $M[1] -map 0:v -map 1:a -c copy -map_metadata -1 -bsf:v $TAG -tag:v hvc1 -movflags +faststart renders/.making_of.mp4 && mv renders/.making_of.mp4 $O; echo "$O with $M[1]:t:r"
if [ -n "$3" ]; then ffmpeg -nostdin -v error -y -f concat -safe 0 -i $Q -i ${MUSIC:-$M[1]} -map 0:v -map 1:a -c:v copy -c:a aac -b:a 112k -map_metadata -1 -bsf:v $TAG -tag:v hvc1 -movflags +faststart "$3"; echo "$3  $(( $(stat -f %z "$3")/1000000. )) MB"; fi; rm $L $Q
