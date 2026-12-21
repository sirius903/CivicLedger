#!/usr/bin/env bash
set -eu
d=mods/CivicLedger
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf '["Ledger"]\n' > "$d/Atlases.json"
printf '\nLedger.png\nsize: 768, 768\nformat: RGBA8888\nfilter: Linear, Linear\nrepeat: none\n' > "$d/Ledger.atlas"
n=0
label(){
 name="$1"; label="$2"; color="$3"; bg="$4"; size="$5"
 if [ "$bg" = none ]; then shape='point 0,0';else shape='roundrectangle 4,4 123,123 34,34';fi
 convert -size 128x128 xc:none -fill "$bg" -draw "$shape" -gravity center -fill "$color" -font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc -pointsize "$size" -annotate +0-6 "$label" "$tmp/$(printf %02d "$n").png"
 printf '%s\n  rotate: false\n  xy: %d, %d\n  size: 124, 124\n  orig: 124, 124\n  offset: 0, 0\n  index: -1\n' "$name" "$((128*(n%6)+2))" "$((128*(n/6)+2))" >> "$d/Ledger.atlas"
 n=$((n+1))
}
for pair in 식료품:식 목재:목 산업철:철 공구:공 산업탄:탄 강재:강 의류:의 가구:가; do
 label "ResourceIcons/${pair%:*} 시세" "${pair#*:}" white '#1b5467' 102
 label "ResourceIcons/${pair%:*} 교역분" "${pair#*:}" white '#994833' 102
done
for pair in '생활 수준:삶' '민간 자본:돈' '산업 부가가치:산' '일손 부족:인'; do
 label "ResourceIcons/${pair%:*}" "${pair#*:}" '#17272b' '#edc16a' 102
done
for key in '식료 조합' '벌목 조합' '제련 공방' '공구 공방' '탄광 조합' '강재 공장' '직물 공방' '가구 공방' '공동 설비소' '생활 협동조합' '시세 게시판' '투자 위임소' '공동 물류망'; do
 name="${key%% *}"; case "$key" in '공동 설비소') name=설비;;'공동 물류망') name=물류;; esac
 label "BuildingIcons/$key" "$name" black none 64
done
montage "$tmp"/*.png -tile 6x6 -geometry 128x128+0+0 -background none PNG32:"$d/Ledger.png"
convert "$d/Ledger.png" -resize 384x384 -background '#f2eee2' -alpha remove labels.png
