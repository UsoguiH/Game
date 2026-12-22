#!/bin/bash
# render the film in chunks: bash render.sh [first] [last]  (chunks of 120 frames, three at a time)
N=${N:-4503};S=120
seq ${1:-0} ${2:-$(( (N-1)/S ))} | xargs -P 3 -I{} bash -c 'i={};a=$((i*'$S'));b=$((a+'$S'));[ $b -gt '$N' ] && b='$N';python3 shoot.py part $a $b q$(printf %02d $i) || python3 shoot.py part $a $b q$(printf %02d $i)'
echo ALLDONE
