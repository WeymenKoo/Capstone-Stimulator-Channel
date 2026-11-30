#!/bin/bash
set -e
cd "$(dirname "$0")"
cp ../b3/*.kicad_sch ../n3/
python3 rename3.py ../n3 >/dev/null
python3 build_libs3.py ../n3
python3 build_interface.py ../n3 ../n3 ../final.net
python3 build_dac.py ../n3 ../n3 ../final.net
python3 build_adc.py ../n3 ../n3 ../final.net
python3 build_cover.py ../n3 ../n3 ../final.net
python3 build_channel.py ../n3 ../n3
python3 build_frames.py ../n3 ../n3
