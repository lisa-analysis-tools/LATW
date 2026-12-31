#!/bin/bash
cd /home/latw/LATW/out && cp -R ../lab/docs docs && cp ../lab/README.md . 
python docs/run_pages.py docs/source/start/quickstart.md 2>&1 | grep -v leaked | tee pages.log
python - <<'P'
import re
s = open("docs/source/start/quickstart.md").read().split("## 3. Fit it")[0]
exec("\n".join(re.findall(r"```python\n(.*?)```", s, re.S)), {})
P
