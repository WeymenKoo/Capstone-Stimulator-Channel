#!/bin/bash
# rebuild n2 from the pristine copy b2: renames first, then every sheet script
set -e
cd "$(dirname "$0")"
cp ../b2/*.kicad_sch ../n2/
python3 rename.py ../n2
for s in "$@"; do python3 build_$s.py ../n2 ../n2 ../live.net; done
