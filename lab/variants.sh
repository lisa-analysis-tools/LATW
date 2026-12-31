#!/bin/bash
for v in "$@"; do cp "lab/v/01_$v.ipynb" tutorials/; done
python scripts/execute_notebooks.py --go-on --out out $(printf 'tutorials/01_%s.ipynb ' "$@")
