#!/usr/bin/env bash
# Build the packages of pins.txt from source, for the CPU, and install them into the
# active Python environment. The Dockerfile runs this after installing
# requirements.txt and build-tools.txt.
#
#   bash build_family.sh <folder for the sources>
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
src=${1:?usage: build_family.sh <folder for the sources>}
mkdir -p "$src"
export CMAKE_BUILD_PARALLEL_LEVEL=${CMAKE_BUILD_PARALLEL_LEVEL:-$(nproc)}

# The packages default to -march=native, which would tie the image to the processor of
# the machine that builds it. These two run on every 64-bit processor since 2009.
case "$(uname -m)" in
    x86_64) march=x86-64-v2 ;;
    aarch64) march=armv8-a ;;
    *) echo "no processor baseline chosen for $(uname -m)" >&2; exit 1 ;;
esac

# Each package reads its own options and ignores the others.
flags=(
    # the LAPACK of the system, and no download when it is missing
    -C cmake.define.GBT_LAPACKE_DETECT_WITH=PKGCONFIG
    -C cmake.define.GBT_LAPACKE_FETCH=OFF
    # kernels behind GBXYZTDIWaveform and GBGPU.run_wave (tutorials 04, 06, 10, X1, X6).
    # Only a GPU build downloads something for them.
    -C cmake.define.GBGPU_WITH_SHAREDMEM=ON
)
for package in GBT LISATOOLS BBHX GBGPU FEW; do
    flags+=(-C "cmake.define.${package}_WITH_GPU=OFF" -C "cmake.define.${package}_MARCH=$march")
done

while read -r -u 3 name url commit _; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    echo "==> $name $commit"
    # All commits and tags, because the version number is counted from the last tag, but
    # only the files of this commit.
    git clone --quiet --filter=blob:none --no-checkout "$url" "$src/$name"
    git -C "$src/$name" checkout --quiet --detach "$commit"
    if [[ -z "${SETUPTOOLS_SCM_PRETEND_VERSION:-}" ]] &&
        ! git -C "$src/$name" describe --tags --match '*[0-9]*' >/dev/null; then
        echo "$name: no version tag before $commit. Push the tags of the repository," \
            "or set SETUPTOOLS_SCM_PRETEND_VERSION." >&2
        exit 1
    fi
    python -m pip install --no-deps --no-build-isolation "${flags[@]}" "$src/$name"
done 3< "$here/pins.txt"
