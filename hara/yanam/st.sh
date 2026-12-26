#!/bin/bash
# st.sh sheet cols t...: stills, errors once
rm -f out/f/*; timeout 400 python3 out/st.py "$@" 2>&1 | grep -v "^    at" | cut -d' ' -f2- | sort | uniq -c | head -8
