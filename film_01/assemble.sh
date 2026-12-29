#!/bin/bash
# assemble.sh <timeline dir> <first scene> <last scene> <out.mp4> : joins finished drafts, adds sound and burned-in Hindi subtitles
set -e; D=$1; A=$2; B=$3; O=$4; H=$(cd "$(dirname "$0")" && pwd); L=$(mktemp); LEN=(0 15 60 45 30 90 75 45 60 45 90 30 15); ss=0; for ((i=1;i<A;i++)); do ss=$((ss+LEN[i])); done
tot=0; for ((i=A;i<=B;i++)); do echo "file '$H/seq$(printf %02d $i)_draft.mp4'" >> $L; tot=$((tot+LEN[i])); done
ffmpeg -loglevel error -y -itsoffset -$ss -i "$D/subtitles_hi.srt" "$D/part.srt"
ffmpeg -loglevel error -y -f concat -safe 0 -i $L -ss $ss -t $tot -i "$D/mix.wav" -vf "scale=1280:720:flags=lanczos,subtitles=$D/part.srt:force_style='FontName=FreeSans,FontSize=17,Bold=1,Outline=1.6,Shadow=0,MarginV=16'" -af "alimiter=limit=0.84" -map 0:v -map 1:a -r 30 -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -t $tot -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv "$O"; rm -f $L
