#!/bin/bash
# parallel previews: pv.sh script tag
. /tmp/fs/venv/bin/activate; rm -f /tmp/fs/pv_$2?.png
for i in 0 1 2 3; do python $1 $i > /tmp/fs/log$i.txt 2>&1 & done; wait
tail -n 4 /tmp/fs/log0.txt; python -c "
from preview import sheet; sheet([f'/tmp/fs/pv_$2{i}.png' for i in range(4)],'/tmp/fs/pv_$2.jpg',4)"
