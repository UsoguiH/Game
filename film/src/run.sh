#!/bin/bash
# everything, resumable: finished plates and frames are kept. usage: run.sh [width] [spp] [workers]
. /tmp/fs/venv/bin/activate; cd "$(dirname "$0")"; W=${1:-1600}; S=${2:-14}; N=${3:-2}; D=/tmp/fs/fr; mkdir -p $D; rm -f $D/*.lock $D/_*.exr
TH=4 ./plates.sh > /tmp/fs/plates.txt 2>&1
work(){ for t in 1 2; do python render.py 0 1 2 $W $S; done; }
for n in $(seq $N); do work > /tmp/fs/w$n.txt 2>&1 & done
wait; echo finished
