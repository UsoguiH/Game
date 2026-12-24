#!/bin/bash
# everything, resumable: finished plates and frames are kept. usage: run.sh [width] [spp]
. /tmp/fs/venv/bin/activate; cd "$(dirname "$0")"; W=${1:-1600}; S=${2:-14}; D=/tmp/fs/fr; mkdir -p $D; rm -f $D/*.lock $D/_*.exr
work(){ for t in 1 2 3; do python render.py 0 1 2 $W $S; done; }
work > /tmp/fs/ra.txt 2>&1 &
( TH=2 ./plates.sh > /tmp/fs/plates.txt 2>&1; work > /tmp/fs/rb.txt 2>&1 ) &
wait; echo finished
