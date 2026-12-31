"""Copy the tutorials without the lines that hide warnings, run them, and list what they print.

Trial only: nothing in tutorials/ changes.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/latw/LATW")
MUTE = re.compile(r"^(\s*)(warnings\.(filterwarnings|simplefilter)|logging\.disable)\(.*$")

loud = ROOT / "loud"
shutil.copytree(ROOT / "tutorials", loud)
for path in loud.rglob("*.ipynb"):
    notebook = json.loads(path.read_text())
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            cell["source"] = [MUTE.sub(r"\1pass", line) for line in cell["source"]]
    path.write_text(json.dumps(notebook))

names = sys.argv[1:]
files = [str(p) for n in names for p in sorted(loud.rglob(f"{n}*.ipynb"))
         if not n.startswith("X") or "complete" in p.name]
code = subprocess.run([sys.executable, "scripts/execute_notebooks.py", "--out", "out", *files], cwd=ROOT).returncode

for path in sorted((ROOT / "out").glob("*.ipynb")):
    print(f"\n=================== {path.name}")
    for i, cell in enumerate(json.loads(path.read_text())["cells"]):
        for output in cell.get("outputs", []):
            text = "".join(output.get("text", []))
            for line in text.splitlines():
                if output.get("name") == "stderr" or re.search("warn|WARN|BREAKS", line):
                    print(f"[{i}] {line[:600]}")
sys.exit(code)
