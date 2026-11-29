#!/bin/sh
# frames from tools/capture_explode.mjs → media/meddispense-explode.{gif,mp4,mov}
set -e
cd "$(dirname "$0")/../media"
FF=${FFMPEG:-$HOME/opt/anaconda3/bin/ffmpeg}
IN="explode-frames/f_%04d.png"
# GIF: on white, 720 px, 24 fps, shared palette
$FF -y -loglevel error -framerate 24 -i "$IN" -filter_complex "color=white:s=1080x1080[bg];[bg][0:v]overlay=shortest=1,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a" meddispense-explode.gif
# MP4: on white, 1080 px (drop-in for any editor)
$FF -y -loglevel error -framerate 24 -i "$IN" -filter_complex "color=white:s=1080x1080[bg];[bg][0:v]overlay=shortest=1,format=yuv420p" -c:v h264_videotoolbox -b:v 12M -tag:v avc1 -movflags +faststart meddispense-explode.mp4
# MOV: ProRes 4444 with alpha, for layering over footage
$FF -y -loglevel error -framerate 24 -i "$IN" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le meddispense-explode-alpha.mov
ls -la meddispense-explode*
