# LISA Analysis Tools

[![Documentation](https://img.shields.io/badge/docs-lisatools-brightgreen)](https://lisa-analysis-tools.github.io/lisa-analysis-tools)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.17138723.svg)](https://doi.org/10.5281/zenodo.17138723)

`lisatools` is a Python package for the analysis of data from LISA, the space-based
gravitational-wave detector. It has the orbits of the spacecraft and the response of the detector,
noise models, signals in time, frequency and wavelets, likelihoods, and waveforms for the sources of
LISA. On top of these it has a *global fit*, which measures all sources and the noise together.
The code runs on a laptop and on NVIDIA GPUs.

This is the development version of 2.0. The library is meant to stay as it is during 2.x. The global
fit, `lisatools.globalfit`, is experimental and will change.

```python
import numpy as np
from lisatools.sensitivity import get_sensitivity

f = np.logspace(-4, -1, 500)                    # frequencies in Hz
curve = get_sensitivity(f, sens_fn="LISASens", model="scirdv1", return_type="char_strain")
print(f"LISA is most sensitive near {1e3 * f[np.argmin(curve)]:.0f} mHz")
```

## The packages

`lisatools` is one of a family. Most people install `lisaanalysistools` with a few extras and get the
others with it.

| Package | Import | What it is for | Install it yourself? |
|---|---|---|---|
| **lisaanalysistools** (this one) | `lisatools` | detector, noise, signals, likelihoods, global fit | **yes** |
| [gbgpu](https://lisa-analysis-tools.github.io/GBGPU/) | `gbgpu` | waveforms of galactic binaries | comes with the extra `gb` |
| [bbhx](https://lisa-analysis-tools.github.io/BBHx/) | `bbhx` | waveforms of black hole binaries | comes with the extra `mbhb` |
| [eryn](https://lisa-analysis-tools.github.io/Eryn/) | `eryn` | the sampler: tempering, changing numbers of sources | comes along. Useful on its own, also outside LISA |
| [gpubackendtools](https://lisa-analysis-tools.github.io/GPUBackendTools/) | `gpubackendtools` | the CPU and GPU code that all of them share | comes along |
| [FastEMRIWaveforms](https://github.com/BlackHolePerturbationToolkit/FastEMRIWaveforms) | `few` | waveforms of extreme mass-ratio inspirals; a separate project | only for EMRIs |
| [LATW](https://github.com/lisa-analysis-tools/LATW) | | the tutorials, as notebooks | to work through them |

## Install

Version 2.0 is not on PyPI yet. Install it from source, on Linux or macOS, in a new folder. You need
[conda](https://conda-forge.org/download/):

```sh
conda create -n lisatools -c conda-forge --override-channels \
    python=3.12 cxx-compiler fortran-compiler cmake ninja pkgconfig \
    conda-forge/label/lapack_rc::liblapacke
conda activate lisatools
git clone -b dev https://github.com/lisa-analysis-tools/lisa-analysis-tools.git LISAanalysistools
bash LISAanalysistools/install.sh
```

**Do not install the package `lisatools` from PyPI.** It is a different project and writes over the
files of this one. Ours is called `lisaanalysistools` there; its present version is 1.2.8.

[Install](https://lisa-analysis-tools.github.io/lisa-analysis-tools/start/install.html) has the rest:
Windows, GPUs, EMRIs, the extras, small laptops, and the coming beta for pip and uv.

## Learn

- [Quickstart](https://lisa-analysis-tools.github.io/lisa-analysis-tools/start/quickstart.html): ten
  minutes from a noise curve to a small fit.
- [Tutorials](https://github.com/lisa-analysis-tools/LATW/tree/dev/tutorials): the workshop
  notebooks.
- [Add a source](https://lisa-analysis-tools.github.io/lisa-analysis-tools/howto/add_a_source.html):
  your own waveform in a global fit.
- [What's new in 2.0](https://lisa-analysis-tools.github.io/lisa-analysis-tools/about/whats_new.html)
  and [Coming from 1.2](https://lisa-analysis-tools.github.io/lisa-analysis-tools/about/coming_from_1.2.html).

## Get help, and help

Questions, bugs and ideas: open an
[issue](https://github.com/lisa-analysis-tools/lisa-analysis-tools/issues).
[Troubleshooting](https://lisa-analysis-tools.github.io/lisa-analysis-tools/start/troubleshooting.html)
and [Known issues](https://lisa-analysis-tools.github.io/lisa-analysis-tools/about/known_issues.html)
may already have the answer. If you want to change something, read
[CONTRIBUTING.md](https://github.com/lisa-analysis-tools/lisa-analysis-tools/blob/dev/CONTRIBUTING.md).
The people who made this package are in
[CONTRIBUTORS.md](https://github.com/lisa-analysis-tools/lisa-analysis-tools/blob/dev/CONTRIBUTORS.md).

## Cite

Please cite the software on [Zenodo](https://zenodo.org/records/17138723) and the papers behind the
parts you use. The command `lisatools_citations` prints them all as BibTeX, and
`lisatools_citations lisatools.detector` those of one module.

## License

Apache License 2.0, see
[LICENSE](https://github.com/lisa-analysis-tools/lisa-analysis-tools/blob/dev/LICENSE).
