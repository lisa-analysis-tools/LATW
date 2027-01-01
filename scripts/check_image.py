#!/usr/bin/env python3
"""Look for things in a container image that should not be made public.

    docker save IMAGE | gzip > image.tar.gz
    python3 -I scripts/check_image.py image.tar.gz

Reads every layer, so also files that a later layer has deleted, and the record of how the
image was built. Looks for keys and tokens, histories of a shell, folders of git, personal
paths, and data files that are not on the list below. Other people's packages from PyPI are
public already and are left out. Needs only Python. The exit code is 1 if something was found.
It says where, and does not print what.
"""

import json
import re
import sys
import tarfile

SITE = "opt/latw/lib/python3.12/site-packages/"
FAMILY = ("bbhx", "eryn", "few", "fastemriwaveforms", "gbgpu", "gpubackendtools", "lisatools",
          "lisaanalysistools", "phentax")
OURS = re.compile(rf"home/|root/|usr/share/doc/latw/|{SITE}({'|'.join(FAMILY)})", re.I)

SECRET = re.compile(
    rb"gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40}|glpat-[A-Za-z0-9_-]{20}"
    rb"|pypi-AgEI[A-Za-z0-9_-]{20}|hf_[A-Za-z0-9]{34}|AKIA[0-9A-Z]{16}"
    rb"|-----BEGIN [A-Z ]*PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40}")
PERSONAL_PATH = re.compile(rb"/Users/[A-Za-z0-9._-]+/|/home/(?!latw\b)[A-Za-z0-9._-]+/")
PERSONAL_FILE = re.compile(
    r"(^|/)(\.\w*_history|\.netrc|\.git-credentials|\.gitconfig|\.pypirc|\.ssh|\.aws|\.git"
    r"|\.docker|id_(rsa|ed25519)|\.mojito_cache|gf_output[^/]*)(/|$)")

DATA = re.compile(r"\.(h5|hdf5|np[yz]|pkl|pickle|fits|parquet|gwf|dat|csv|zip|tar|t?gz)$", re.I)
KNOWN_DATA = re.compile("|".join([
    r"home/latw/few-data/",
    r"home/latw/\.cache/gb_lookup_tables/",  # made by the Dockerfile
    r"usr/share/doc/latw/BBHx-source\.tar\.gz$",
    SITE + r"lisatools/(orbit_files|galfor_modulation)/",
    SITE + r"lisatools/globalfit/stock/erebor/verification_binaries\.csv$",
]))


def walk(path):
    """Yield (layer, file, size, content) for all files, and ("", "record", ...) for the record."""
    with tarfile.open(path, "r|*") as image:
        for blob in image:
            if not blob.isfile() or not blob.size:
                continue
            stream = image.extractfile(blob)
            if stream.peek(1)[:1] in (b"{", b"["):
                yield "", "record " + blob.name, blob.size, stream.read()
                continue
            try:
                layer = tarfile.open(fileobj=stream, mode="r|*")
            except tarfile.ReadError:  # for example the one line of the file oci-layout
                continue
            for item in layer:
                content = layer.extractfile(item).read() if item.isfile() else b""
                yield blob.name, item.name.removeprefix("./"), item.size, content


def main(path):
    found, layers, home = [], {}, {}
    for layer, name, size, content in walk(path):
        layers[layer] = layers.get(layer, 0) + size
        from_pypi = name.startswith(SITE) and not OURS.match(name)
        if SECRET.search(content) and not from_pypi:
            found.append((name, "a key or token"))
        if layer and PERSONAL_FILE.search(name) and not from_pypi:
            found.append((name, "a personal file"))
        if (not layer or OURS.match(name)) and (hits := PERSONAL_PATH.findall(content)):
            found.append((name, f"{len(hits)} personal path(s)"))
        if DATA.search(name) and OURS.match(name):
            print(f"data  {size / 1e6:8.2f} MB  {name}")
            if not KNOWN_DATA.match(name):
                found.append((name, "a data file that is not on the list"))
        if name.startswith("home/"):
            folder = "/".join(name.split("/")[:3])
            home[folder] = home.get(folder, 0) + size
    if len(layers) < 3:
        sys.exit(f"{path}: this is not an image, or its format is new")
    for folder, size in sorted(home.items()):
        print(f"home  {size / 1e6:8.2f} MB  {folder}")
    print(f"{len(layers) - 1} layers, {sum(layers.values()) / 1e9:.2f} GB")
    for name, what in found:
        print(f"FOUND {what}: {name}")
    print("FOUND nothing" if not found else f"{len(found)} findings")
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
