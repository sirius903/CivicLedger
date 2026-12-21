#!/usr/bin/env bash
# Repack the CivicLedger 5x5 source into the slots in Ledger.atlas. Requires ImageMagick 6.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
edges=(0 257 502 747 1000 1254)
rows=(0 260 510 758 1010 1254)
n=0
for ((i=0;i<25;i++)); do
 x=$((i%5)); y=$((i/5))
 box="$((edges[x+1]-edges[x]))x$((rows[y+1]-rows[y]))+${edges[x]}+${rows[y]}"
 convert dev/glyphs.png -crop "$box" +repage -alpha extract -threshold 50% -bordercolor black -border 1 -trim +repage -negate -alpha copy -channel A -negate +channel -fill black -colorize 100 "$tmp/base.png"
 convert "$tmp/base.png" -resize 114x114 -gravity center -background none -extent 128x128 "$tmp/slot$(printf %02d "$n").png"
 n=$((n+1))
 if ((i<8)); then
  convert "$tmp/base.png" -resize 105x84 -gravity center -background none -extent 128x94 -gravity north -extent 128x128 -fill black -draw 'polygon 17,108 39,93 39,102 89,102 89,93 111,108 89,123 89,114 39,114 39,123' "$tmp/slot$(printf %02d "$n").png"
  n=$((n+1))
 fi
done
montage "$tmp"/slot*.png -tile 6x6 -geometry 128x128+0+0 -background none PNG32:Ledger.png
