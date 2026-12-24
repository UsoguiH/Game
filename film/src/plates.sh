#!/bin/bash
# final background plates, one after another; finished ones are kept
cd "$(dirname "$0")"; P="$(cd ../out/plates && pwd)"
p(){ [ -f "$P/$2.ok" ] || { python plate.py $1 "$P/$2.exr" $3 $4 ${TH:-4} | grep "^done" && touch "$P/$2.ok"; }; }
for i in 0 1 2 3 4; do p fog$i lo$i 740 10; done
p flash flash 1110 24; p gold gold 1110 24; p fog0 hi 2220 40
echo ALLDONE
