#!/bin/bash
cd "$(mktemp -d)" || exit 1
L=/home/latw/LATW/lab O=/home/latw/LATW/out
b() { n=$1; shift; echo "===== $n: $*"; ( time python -W ignore "$L/global_b.py" "$n" "$@" ) > "$O/$n.log" 2>&1; tail -3 "$O/$n.log"; }
case $1 in
1) b v1 galfor=1 nit=100;;
2) b v2 galfor=0 nit=100 hi=6e-3; b v2b galfor=0 nit=100 hi=6e-3 lo=2e-3;;
3) b v3 galfor=1 nit=100 hi=6e-3; b v3b galfor=1 nit=100 hi=6e-3 seed=4;;
esac
