#!/bin/sh
# Makes the pictures of the home page from the five photographs: sh tools/photos.sh wide phone tree triangle cobra
set -e; I=public/img
convert "$1" -resize "2400x>" -quality 82 -define webp:method=6 $I/home-wide.webp
convert "$2" -resize '1080x>' -quality 82 -define webp:method=6 $I/home-tall.webp
convert "$1" -gravity southwest -crop 52%x62%+0+0 +repage -resize '1400x>' -quality 82 $I/home-lotus.webp
for p in tree:"$3" triangle:"$4" cobra:"$5"; do convert "${p#*:}" -resize '900x>' -quality 82 -define webp:method=6 $I/h-${p%%:*}.webp; done
