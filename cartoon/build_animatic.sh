#!/usr/bin/env bash
# Assemble the 45s vertical animatic (1080x1920@30) from keyframes.
# Usage: bash cartoon/build_animatic.sh   (output: cartoon/output/pilot_animatic.mp4)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p frames output

FPS=30
declare -A DUR=( [1]=7 [2]=8 [3]=10 [4]=10 [5]=10 )
declare -A IMG=( [1]=kf1_lekha_desk [2]=kf2_two_shot [3]=kf3_lekha_closeup [4]=kf4_sanya_workbench [5]=kf5_chaos_wide )

for i in 1 2 3 4 5; do
  d=${DUR[$i]}; frames=$((d * FPS)); img=${IMG[$i]}
  # crop 1536x2752 to exact 9:16, then slow push-in/out
  if [ $((i % 2)) -eq 1 ]; then
    z="1+0.10*on/${frames}"
  else
    z="1.10-0.10*on/${frames}"
  fi
  vf="scale=2700:4840:force_original_aspect_ratio=increase,crop=2700:4800,zoompan=z='${z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=${frames}:s=1080x1920:fps=${FPS}"
  if [ "$i" -eq 5 ]; then
    # camera shake: jittering crop, then back to 1080x1920
    vf="$vf,crop=1040:1856:x='20+20*sin(2*PI*t*3.1)':y='32+16*sin(2*PI*t*4.3)+16*cos(2*PI*t*2.7)',scale=1080:1920"
  fi
  ffmpeg -y -loglevel error -loop 1 -i "assets/${img}.png" -vf "$vf" \
    -frames:v "$frames" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "frames/scene${i}.mp4"
  echo "scene $i done (${d}s)"
done

: > frames/list.txt
for i in 1 2 3 4 5; do echo "file 'scene${i}.mp4'" >> frames/list.txt; done
ffmpeg -y -loglevel error -f concat -safe 0 -i frames/list.txt -c copy frames/all.mp4
# blackout at 0:43, hold black to 0:45
ffmpeg -y -loglevel error -i frames/all.mp4 \
  -vf "fade=t=out:st=43:d=0.4" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  output/pilot_animatic.mp4
echo "built output/pilot_animatic.mp4"
