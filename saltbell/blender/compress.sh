#!/bin/sh
# Meshopt-compresses the packed models into public/look. Needs @gltf-transform/cli 4.5.1 on the path.
# Usage: compress.sh <folder with the raw .glb files>
out="$(dirname "$0")/../public/look"
squash() { [ -f "$1" ] && gltf-transform meshopt "$1" "$out/$2" --level high --quantize-position 16 --quantize-normal 10 --quantize-texcoord 14 --quantize-generic 10 && ls -l "$out/$2"; }
squash "$1/ribs_raw.glb" ribs.glb
squash "$1/ivara_body.glb" ivara.glb
squash "$1/hair_raw.glb" ivara_hair.glb
