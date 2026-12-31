#!/bin/bash
cd "$(mktemp -d)" || exit 1
L=/home/latw/LATW/lab O=/home/latw/LATW/out
one() { n=$1; shift; echo "===== $n: $*"; ( time python -W ignore "$L/first_fit.py" "$n" "$@" ) > "$O/$n.log" 2>&1; tail -3 "$O/$n.log"; }
export NW=4 LEAVES=1
REP=2 one one_r2 200 2e-22 14 15e-12
REP=10 one one_r10 200 2e-22 14 15e-12
REP=25 one one_r25 200 2e-22 14 15e-12
REP=25 one one_noisy 200 2e-22 14 45e-12
REP=25 one one_long 200 2e-22 30 15e-12
LEAVES=2 REP=25 one two_r25 200 2e-22 14 15e-12
