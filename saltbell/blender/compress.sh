#!/bin/sh
# Meshopt-compresses the packed models into public/look. Needs @gltf-transform/cli 4.5.1 on the path.
# Usage: compress.sh <folder with the raw .glb files> [name ...]
out="$(dirname "$0")/../public/look"; raw="$1"; shift
for n in ${*:-ribs ivara warden clips}; do
  f="$raw/${n}_raw.glb"; [ -f "$f" ] || continue
  if [ "$n" = clips ]; then gltf-transform resample "$f" "$raw/$n.tmp.glb" --tolerance 0.0002 && f="$raw/$n.tmp.glb"; fi
  gltf-transform meshopt "$f" "$out/$n.glb" --level high --quantize-position 16 --quantize-normal 10 --quantize-texcoord 14 --quantize-generic 10 && ls -l "$out/$n.glb"
done
