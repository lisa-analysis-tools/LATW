# Install

```{warning}
**The name is `lisaanalysistools`.** You install `lisaanalysistools` and import `lisatools`. The
package `lisatools` on PyPI is a different project. Do not install it: it writes over the files of
this one.
```

| Your computer | What to do |
|---|---|
| Linux, or a Mac with an Apple processor | install from source (next section) |
| Windows | do the same inside [WSL2](https://learn.microsoft.com/windows/wsl/install), Microsoft's Linux for Windows |
| a Mac with an Intel processor | the same, but `SKIP_PHENTAX=1 bash LISAanalysistools/install.sh`. This leaves out one waveform of massive black holes: it needs a version of JAX that does not exist for this processor |
| you want to follow the workshop | use its container, which has everything in it: [the instructions](https://github.com/lisa-analysis-tools/LATW/blob/dev/INSTALL.md) |

Python 3.12 or newer is needed. A GPU is not.

## Today: from source

Version 2.0, which these pages describe, is not on PyPI yet. `pip install lisaanalysistools` gives
you 1.2.8, which has no global fit and other names in many places.

You need [conda](https://conda-forge.org/download/), and on a Mac the command line tools
(`xcode-select --install`). Start in a new, empty folder: the script puts the other packages of
[the family](../index.rst) next to this one.

```sh
conda create -n lisatools -c conda-forge --override-channels \
    python=3.12 cxx-compiler fortran-compiler cmake ninja pkgconfig \
    conda-forge/label/lapack_rc::liblapacke
conda activate lisatools

git clone -b dev https://github.com/lisa-analysis-tools/lisa-analysis-tools.git LISAanalysistools
bash LISAanalysistools/install.sh
```

The script compiles several packages. It downloads about 1 GB, takes a few minutes on a new computer and
longer on an old one, and needs 4 GB on the disk. It worked if it ends with `==> done`.

You can leave parts out. `SKIP_FEW=1` leaves out the EMRI waveforms and `SKIP_PHENTAX=1` one
waveform of massive black holes; write them before `bash`.

To update later:

```sh
bash LISAanalysistools/install.sh --pull-only     # the newest Python code, nothing is compiled
bash LISAanalysistools/install.sh                 # everything, when compiled code has changed
```

## Check it

```python
import lisatools

print(lisatools.__version__, lisatools.__file__)
print("CPU code works:", lisatools.has_backend("cpu"))
```

The path has to end in `lisatools/__init__.py` inside your `LISAanalysistools` folder. If it does
not, or if `has_backend` does not exist, the wrong package is there: see
[Troubleshooting](troubleshooting.md). Then try the [Quickstart](quickstart.md).

## Soon: with pip or uv

**Not available yet.** The first beta will be 2.0.0b1. Nothing is compiled then:

```sh
pip install "lisaanalysistools[globalfit,gb,plot]==2.0.0b1"
uv pip install --prerelease allow "lisaanalysistools[globalfit,gb,plot]==2.0.0b1"
```

Name the version, as above: pip and uv pass over beta versions unless you ask for them.

| System | Python | |
|---|---|---|
| Linux x86-64 | 3.12, 3.13, 3.14 | CPU, and GPUs with CUDA 12 or 13 |
| Linux arm64 | 3.12, 3.13, 3.14 | CPU |
| macOS 15 or later, Apple processor | 3.12, 3.13, 3.14 | CPU |

## Extras

`pip install lisaanalysistools` installs the library: orbits, the response of the detector, noise,
signals, likelihoods and sampling tools. The rest comes as *extras*, the words in the square
brackets:

| Extra | For |
|---|---|
| `gb` | galactic binaries |
| `mbhb` | massive and stellar-mass black hole binaries |
| `globalfit` | the global fit; add the extras of its sources |
| `mojito` | reading the files of *mojito*, a set of simulated LISA data |
| `plot` | the plotting functions |
| `all` | all of the above |

If a package is missing, the error names the extra. `install.sh` installs what all of them need,
except `mpi4py`.

## EMRIs

There is no extra for extreme mass-ratio inspirals. They need a version of
[FastEMRIWaveforms](https://github.com/BlackHolePerturbationToolkit/FastEMRIWaveforms) that is not
on PyPI: its branch `gpu_backend`. `install.sh` builds it, unless you set `SKIP_FEW=1`.

The first EMRI waveform downloads a file of 5.1 GB, and all of it is loaded into memory. Allow 8 GB
of free memory.

## A GPU

An NVIDIA GPU on Linux makes a large fit possible. Smaller work runs well without one.

*From source,* `install.sh` compiles the GPU code when it finds NVIDIA's compiler `nvcc`. You also
need CuPy for your version of CUDA, for example `pip install cupy-cuda12x`. The command
`nvidia-smi` shows the version.

*With pip,* when the beta is there, use another package name: `lisaanalysistools-cuda12x` or
`lisaanalysistools-cuda13x`. The same holds for `gbgpu` and `bbhx`.

Then ask for it:

<!-- not run: needs a GPU -->
```python
lisatools.get_backend("cuda12x")
```

If something is missing, the error says what. You choose between the CPU and the GPU when you make an
object, for example `EqualArmlengthOrbits(force_backend="cuda12x")`. Without `force_backend`,
lisatools takes a GPU if it finds one.

## Several processes

`fit.sample()` runs a global fit in one process and needs nothing more. `fit.run()` spreads it over
several processes with MPI. For it, install `mpi4py`: `conda install -c conda-forge mpi4py`, or on a
cluster a build for the MPI that is there.

## A laptop with 8 GB

It is enough for the library, the Quickstart and small fits. Three habits help:

- Make the orbits with a coarse grid: `EqualArmlengthOrbits(dt=600.0, linear_interp_setup=False)`.
  The default grid takes 2 GB more. A galactic-binary waveform changes by one part in 10⁸.
- Leave out EMRIs.
- Run one Python session at a time. Close notebooks that you no longer need.

[Memory and scaling](../concepts/memory.md) says how much larger fits take.

## Changing the code

`install.sh` installs links to the folders, so a change in a Python file is active the next time you
start Python. After a change in a C++ or CUDA file (`.cu`, `.cxx`, `.hh`, `.hpp`), compile that
package again, in its folder:

```sh
export PIP_CONSTRAINT="path/to/LISAanalysistools/constraints/sprint.txt"
pip install --no-build-isolation -e . \
    --config-settings=cmake.define.GBT_LAPACKE_DETECT_WITH=PKGCONFIG
```

The constraint file keeps `nanobind` at one version in all packages. With different versions they do
not recognize each other's objects.

Tests are in `tests/`. Run the ones that match your change, not all of them: some need a GPU or more
memory than a laptop has.

```sh
python -m unittest tests.test_detector
```

More is in [CONTRIBUTING.md](https://github.com/lisa-analysis-tools/lisa-analysis-tools/blob/dev/CONTRIBUTING.md)
and at the top of `install.sh`, which lists all its options.
