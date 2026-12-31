#!/bin/bash
cd "$(mktemp -d)" || exit 1
L=/home/latw/LATW/lab O=/home/latw/LATW/out
one() { n=$1; shift; echo "===== $n: $*"; ( time python -W ignore "$L/first_fit.py" "$n" "$@" ) > "$O/$n.log" 2>&1; tail -3 "$O/$n.log"; }
b() { n=$1; shift; echo "===== $n: $*"; ( time python -W ignore "$L/global_b.py" "$n" "$@" ) > "$O/$n.log" 2>&1; tail -3 "$O/$n.log"; }
b b_default
b b_seed2 seed=2
b b_start start=1
b b_noise start=1 noise=3
b b_long start=1 nt=1024
export NW=4 LEAVES=1 REP=25
one gb_2000 2000 2e-22 14 15e-12
GB_NTEMPS=8 one gb_2000_t8 2000 2e-22 14 15e-12
