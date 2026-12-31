#!/bin/bash
cp -R /home/latw/LATW/lab "$(mktemp -d)/x" 2>/dev/null
cd /home/latw/LATW/out && cp -R ../lab/docs docs && cp ../lab/README.md . 
python docs/run_pages.py docs/source/start/quickstart.md docs/source/howto/add_a_source.md docs/source/howto/three_ways_in.md docs/source/start/troubleshooting.md 2>&1 | grep -v leaked | tee pages.log
