import sys, nbformat
from pathlib import Path
from nbclient import NotebookClient
for f in map(Path, sys.argv[1:]):
    nb = nbformat.read(f, 4)
    for c in nb.cells:
        if c.cell_type == "code": c.outputs = []
    NotebookClient(nb, allow_errors=True, resources={"metadata": {"path": str(f.parent)}}).execute()
    code = [i for i, c in enumerate(nb.cells) if c.cell_type == "code"]
    bad = [(i, o.ename, o.evalue.strip().splitlines()[-1][:160] if o.evalue.strip() else "") for i in code for o in nb.cells[i].outputs if o.output_type == "error"]
    print(f"{f.name}: {len(code)} code cells, {len(bad)} with an error")
    for b in bad: print("  cell", *b)
