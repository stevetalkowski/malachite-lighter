# three versions of the short film for the web, from the large 10-bit file: Apple devices (HEVC), other browsers (AV1), anything else (H.264)
S=renders/vintage_lighter_film.mp4; O=github_page/media; C=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -map_metadata -1 -movflags +faststart)
ffmpeg -nostdin -v error -y -i $S -c:v libx265 -preset slow -crf 21 -pix_fmt yuv420p10le -x265-params log-level=none:aq-mode=3:sao=0:psy-rd=2:rskip=0:pools=6 -tag:v hvc1 $C $O/film_hevc.mp4 &
ffmpeg -nostdin -v error -y -i $S -c:v libsvtav1 -preset 5 -crf 30 -pix_fmt yuv420p10le -svtav1-params film-grain=6:film-grain-denoise=0:tune=0 $C $O/film_av1.mp4 2>/dev/null &
ffmpeg -nostdin -v error -y -i $S -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -profile:v high -x264-params aq-mode=3:aq-strength=1.0:deblock=-1,-1:threads=5 $C $O/film_h264.mp4 &
wait; ls -la $O/film_* | cut -c25-
