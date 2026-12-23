#!/usr/bin/env bash
# Rebuild the game atlas using the included black-and-white sheets and ImageMagick 6.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/dev"
cp dev/{glyphs.png,labels.sh} "$tmp/dev"
bash "$tmp/dev/labels.sh"
# Project ink onto each axis and choose the nearest clear gutter between neighboring cells.
cuts() {
 convert "$1" -colorspace Gray -threshold 50% -negate -scale "$2" -depth 8 gray:- |
 od -An -v -tu1 | awk -v n="$3" '{
 for(j=1;j<=NF;j++) a[w++]=$j
 } END {
 print 0
 for(k=1;k<n;k++){
 m=k*w/n; v=99999
 for(i=int(m-w/n*0.32);i<=m+w/n*0.32;i++){
 score=a[i]*100+(m-i)^2/1000
 if(score<v){v=score; d=i}
 }
 print d
 }print w
 }'
}
for z in 0 1 2 3 4;do
 file="dev/sheet$z.png"
 mapfile -t xs < <(cuts "$file" "$(identify -format %w "$file")x1!" 6)
 mapfile -t ys < <(cuts "$file" "1x$(identify -format %h "$file")!" 5)
 if [[ $z == 4 ]]; then xs=(0 235 446 685 904 1134 1374); ys=(0 262 498 724 956 1145); fi
 echo "$z  x ${xs[*]}   y ${ys[*]}"
 for ((i=0;i<30;i++));do
 x=$((i%6));y=$((i/6))
 box="$((xs[x+1]-xs[x]))x$((ys[y+1]-ys[y]))+${xs[x]}+${ys[y]}"
 convert "$file" -crop "$box" +repage -colorspace Gray -threshold 50% -bordercolor white -border 1 -trim +repage -transparent white -channel RGB -fill black -colorize 100 +channel "$tmp/$z-$i.png"
 done
done
n=0
printf '\nLedger.png\nsize: 1920, 1920\nformat: RGBA8888\nfilter: Linear, Linear\nrepeat: none\n' >"$tmp/Ledger.atlas"
while IFS='|' read -r source mode name;do
 dst="$tmp/slot$(printf '%03d' "$n").png"
 if [[ $source = base* ]];then
  k=${source#base}
  convert "$tmp/Ledger.png" -crop "128x128+$((128*(k%6)))+$((128*(k/6)))" +repage "$tmp/b.png"
  src="$tmp/b.png"
 else src="$tmp/$source.png";fi
 args=(-resize 112x112 -gravity center -background none -extent 128x128)
 case $mode in
 trade) args=(-resize 105x82 -gravity center -background none -extent 128x94 -gravity north -extent 128x128 -fill black -draw 'polygon 17,108 39,93 39,102 89,102 89,93 111,108 89,123 89,114 39,114 39,123');;
 expand) args=(-resize 88x88 -gravity center -background none -extent 104x104 -gravity northwest -extent 128x128 -fill black -draw 'rectangle 85,98 122,109 rectangle 98,85 109,122');;
 white) args+=(-channel RGB -fill white -colorize 100 +channel);;
 keep) args=();;
 esac
 convert "$src" "${args[@]}" "PNG32:$dst"
 printf '%s\n  rotate: false\n  xy: %d, %d\n  size: 124, 124\n  orig: 124, 124\n  offset: 0, 0\n  index: -1\n' "$name" "$((128*(n%15)+2))" "$((128*(n/15)+2))" >>"$tmp/Ledger.atlas"
 n=$((n+1))
done <dev/atlas.txt
test "$n" -gt 156 && test "$n" -le 225
montage "$tmp"/slot*.png -tile 15x15 -geometry 128x128+0+0 -background none PNG32:Ledger.png
mv "$tmp/Ledger.atlas" Ledger.atlas
echo "$n icons"
python dev/aliases.py
