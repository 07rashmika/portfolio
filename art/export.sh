#!/usr/bin/env bash
# Turns the PNGs from render.py into the web images. Usage: art/export.sh <render output dir>   (needs ImageMagick)
set -euo pipefail
in=$1
root=$(cd "$(dirname "$0")/.." && pwd)
web=$root/public/images/shelf og=$root/assets/og
mkdir -p "$web" "$og"
for png in "$in"/*.png; do
  name=$(basename "$png" .png)
  case $name in
    cabinet-*) q=76 size=100% ;;
    spine-*) q=78 size=x1100 ;;
    *) q=84 size=100% ;;
  esac
  magick "$png" -resize $size -quality $q -define webp:alpha-quality=85 -define webp:method=6 "$web/$name.webp"
done
# The link-preview renderer can't read WebP, so it gets small JPEGs: the spines and the upper shelf.
for png in "$in"/spine-*.png; do
  magick "$png" -resize x560 -quality 85 "$og/$(basename "$png" .png).jpg"
done
# 0.07m of margin left and right, from the crown down to the underside of the upper shelf
W=$(magick identify -format %w "$in/cabinet-tall.png")
H=$(magick identify -format %h "$in/cabinet-tall.png")
crop=$(awk -v w="$W" -v h="$H" 'BEGIN { s = w / 0.608; printf "%dx%d+%d+%d", 0.504 * s, 0.371 * s, 0.052 * s, 0.069 * s }')
magick "$in/cabinet-tall.png" -background '#2b1a10' -flatten -crop "$crop" +repage -resize 1120x -quality 86 "$og/shelf.jpg"
