#!/bin/bash
# Uzycie: tools/build.sh <sciezka do bfstool 1.1.0>   -> dist/fo2-hard-ai.zip
# Obecna wersja Steam/Zoom czyta skrypty z data/scripts/<proporcje ekranu>/, nie z data/scripts/.
# Dlatego ten sam plik jest w archiwum pod kazda z tych sciezek.
set -euo pipefail
BFS=$1; cd "$(dirname "$0")/.."; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
O=$W/out/fo2-hard-ai; mkdir -p "$O" dist
for n in 1:1_trudny 2:2_bardzo_trudny 3:3_masakra 4:0_test; do
  d=${n%%:*}; t=${n##*:}; s=$W/s$d; mkdir -p "$O/$t" "$W/x$d"
  for p in . 16_9 16_10 21_9; do
    mkdir -p "$s/data/scripts/$p"; sed "s/^DIFFICULTY = .*/DIFFICULTY = $d/" src/data/scripts/handicap.bed > "$s/data/scripts/$p/handicap.bed"
    grep -qx "DIFFICULTY = $d" "$s/data/scripts/$p/handicap.bed"
  done
  "$BFS" archive --compression zlib --format v2 --file-version 05050420 --filter all --copy-filter none \
    --level 9 --align-front --align 4096 --no-progress "$O/$t/ai.bfs" "$s"
  test "$("$BFS" list --format v2 --raw --no-progress "$O/$t/ai.bfs" | tr -d '\r' | sort | tr '\n' ' ')" = \
    "data/scripts/16_10/handicap.bed data/scripts/16_9/handicap.bed data/scripts/21_9/handicap.bed data/scripts/handicap.bed "
  "$BFS" extract --format v2 --no-progress "$O/$t/ai.bfs" "$W/x$d"; diff -r "$s" "$W/x$d"
done
sed "s/$/\r/" CZYTAJ.txt > "$O/CZYTAJ.txt"
rm -f dist/fo2-hard-ai.zip; (cd "$W/out" && python3 -m zipfile -c "$OLDPWD/dist/fo2-hard-ai.zip" fo2-hard-ai)
python3 -m zipfile -l dist/fo2-hard-ai.zip
