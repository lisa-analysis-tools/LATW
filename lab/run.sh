#!/bin/bash
# what a newcomer tries after tutorial 01; runs inside the container
cd "$(mktemp -d)" || exit 1
L=/home/latw/LATW/lab O=/home/latw/LATW/out
one() { n=$1; shift; echo "===== $n: $*"; ( time python -W ignore "$L/first_fit.py" "$n" "$@" ) > "$O/$n.log" 2>&1; grep -v "leaked\|GB_COLUMN" "$O/$n.log" | sed -n '/^BUILD/,$p' | tail -45; grep -A3 Traceback "$O/$n.log" | head; tail -4 "$O/$n.log"; }
NW=4 one base 200 1.5e-22 14 15e-12
NW=4 one loud 200 3e-22 14 15e-12
NW=4 one noisy 200 1.5e-22 14 45e-12
NW=4 one long 200 1.5e-22 30 15e-12
NW=4 one short 100 3e-22 7 15e-12
