#!/bin/bash
# usage: render.sh deck.pptx outprefix slides...
W=$(dirname $1); IN=$1; OUT=$2; shift 2
P=/root/.claude/skills/synced/9bf50f97-a337-4b6b-8c8b-ebd229b7e0d3_d565bc3b-4006-4195-b033-a8c25dfdc114/pptx
T=$(mktemp -d -p /tmp/claude-0/-home-user-meta/c5704ca0-f1ca-5695-b9e0-a810fbe166a9/scratchpad)
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $IN $T/u
sed -i 's/ show="0"//' $T/u/ppt/slides/slide*.xml
(cd $T/u && zip -qXrD ../r.pptx .)
(cd $T && timeout 300 python3 $P/scripts/office/soffice.py --headless --convert-to pdf r.pptx >/dev/null 2>&1)
for n in "$@"; do pdftoppm -jpeg -r 80 -f $n -l $n $T/r.pdf $OUT$n; done
echo $T
