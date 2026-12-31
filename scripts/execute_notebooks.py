#!/usr/bin/env python3
"""Execute the tutorials one after the other and report what happened.

Every notebook runs in its own process, on a copy: the notebooks in the repository are
not changed. Needs nbclient and nbformat, which come with Jupyter.

    python scripts/execute_notebooks.py                         # all of them
    python scripts/execute_notebooks.py tutorials/04_*.ipynb    # only these
    python scripts/execute_notebooks.py --out executed --minutes 30

The output folder then holds the executed notebooks (one that stopped has its results up
to that cell, and the error) and a table of run times and peak memory, results.md and
results.csv. The exit code is 1 if a notebook stopped.
"""

import argparse
import csv
import os
import pkgutil
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Notebooks that need a part of lisatools which the version in container/pins.txt may not
# have yet: its name, and the pull request that adds it. They run as soon as it is there.
# Remove the entry once the pin has moved past that pull request.
NEEDS = {
    "09_ReadAStore.ipynb": ("lisatools.open_store", "lisa-analysis-tools #116"),
    "11_BlocksAndOneWalker.ipynb": (
        "lisatools.globalfit.singlewalker", "lisa-analysis-tools #126"),
}


def why_not(name):
    """Why this notebook cannot run with the installed lisatools; empty if it can."""
    if name not in NEEDS:
        return ""
    needed, source = NEEDS[name]
    try:
        pkgutil.resolve_name(needed)
        return ""
    except AttributeError:
        return f"needs {needed} ({source})"


def all_notebooks():
    """The tutorials, and the answers of the exercises (the exercises have empty cells)."""
    tutorials = ROOT / "tutorials"
    return [*sorted(tutorials.glob("[0-9]*.ipynb")),
            *sorted(tutorials.glob("further/answers/*-complete.ipynb"))]


def where_it_stopped(cells):
    """Index of the cell with the error, else of the last cell that was started."""
    code = [(i, cell) for i, cell in enumerate(cells) if cell.cell_type == "code"]
    failed = [i for i, cell in code if any(o.output_type == "error" for o in cell.outputs)]
    started = [i for i, cell in code if cell.execution_count is not None]
    return failed[0] if failed else started[-1] if started else None


def execute(source, target, minutes, go_on=False):
    """Run one notebook in this process and write it, also if a cell fails."""
    import nbformat
    from nbclient import NotebookClient

    def out_of_time(signum, frame):
        raise TimeoutError(f"stopped after {minutes:g} minutes")

    notebook = nbformat.read(source, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs, cell.execution_count = [], None
    client = NotebookClient(notebook, allow_errors=go_on, resources={"metadata": {"path": str(source.parent)}})
    signal.signal(signal.SIGALRM, out_of_time)
    signal.alarm(max(1, round(60 * minutes)))
    try:
        client.execute()
        bad = [(i, o) for i, c in enumerate(notebook.cells) if c.cell_type == "code"
               for o in c.outputs if o.output_type == "error"]
        for i, o in bad:
            print(f"error in cell {i}: {o.ename}: {str(o.evalue)[:300]}")
        if bad:
            print(f"cell {bad[0][0]}: {len(bad)} cells with an error, first {bad[0][1].ename}")
        return int(bool(bad))
    except Exception as error:
        lines = re.sub(r"\x1b\[[0-9;]*m", "", str(error)).strip().splitlines() or [""]
        print(f"cell {where_it_stopped(notebook.cells)}: {type(error).__name__}: {lines[-1]}")
        return 1
    finally:
        signal.alarm(0)
        nbformat.write(notebook, target)


def run(source, out, minutes, go_on=False):
    """Run one notebook in a child process. Returns result, minutes, peak GB and message."""
    log = out / f"{source.stem}.log"
    start = time.monotonic()
    with open(log, "w") as stream:
        child = subprocess.Popen(
            [sys.executable, __file__, "--child", *["--go-on"] * go_on, "--minutes", str(minutes), "--out", str(out),
             str(source)],
            stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        while not (done := os.wait4(child.pid, os.WNOHANG))[0]:
            # The child keeps the time limit itself. This is for one that does not react.
            if time.monotonic() - start > 60 * minutes + 120:
                os.killpg(child.pid, signal.SIGKILL)
            time.sleep(0.5)
    _, status, usage = done
    child.returncode = os.waitstatus_to_exitcode(status)
    # of the largest process, which is the kernel. Linux counts in units of 1024 bytes
    memory = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024) / 1e9
    message = ""
    if child.returncode:
        found = [x for x in log.read_text(errors="replace").splitlines() if x.startswith("cell ")]
        message = found[-1] if found else f"exit code {child.returncode}, see {log.name}"
    return "FAILED" if child.returncode else "ok", (time.monotonic() - start) / 60, memory, message


def write_tables(rows, out):
    with open(out / "results.csv", "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["notebook", "result", "minutes", "peak memory [GB]", "message"])
        writer.writerows((n, r, f"{t:.2f}", f"{m:.2f}", text) for n, r, t, m, text in rows)
    with open(out / "results.md", "w") as stream:
        stream.write("| Notebook | Result | Minutes | Peak memory [GB] | Message |\n")
        stream.write("|---|---|---|---|---|\n")
        for n, r, t, m, text in rows:
            text = text.replace("|", "\\|")
            stream.write(f"| {n} | {r} | {t:.1f} | {m:.1f} | {text} |\n")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("notebooks", nargs="*", type=Path)
    parser.add_argument("--out", type=Path, default=Path("executed"),
                        help="output folder (default: executed)")
    parser.add_argument("--minutes", type=float, default=30,
                        help="time limit for one notebook (default: 30)")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--go-on", action="store_true", help="go on after a cell with an error")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out.resolve()
    notebooks = [path.resolve() for path in args.notebooks or all_notebooks()]
    if args.child:
        return execute(notebooks[0], out / notebooks[0].name, args.minutes, args.go_on)

    rows = []
    for source in notebooks:
        if reason := why_not(source.name):
            row = ("not run", 0.0, 0.0, reason)
        else:
            print(f"{time.strftime('%H:%M:%S')} {source.stem}", flush=True)
            row = run(source, out, args.minutes, args.go_on)
        rows.append((source.stem, *row))
        print("         {}, {:.1f} min, {:.1f} GB {}".format(*row), flush=True)
        write_tables(rows, out)  # each time, so that a job that is cancelled leaves a table
    return int(any(result == "FAILED" for _, result, *_ in rows))


if __name__ == "__main__":
    sys.exit(main())
