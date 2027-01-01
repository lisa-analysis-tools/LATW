# What is in this image, and under which licences

This image is a collection of separate programs. Each keeps its own licence. The files named
here are in the folder `/usr/share/doc/latw` of the image, and in `container/` of
<https://github.com/lisa-analysis-tools/LATW>.

## The LISA packages

They are compiled from the commits in `pins.txt`, with `build_family.sh`, without any change.

| Package | Licence | Source |
|---|---|---|
| tutorials (LATW) | Apache-2.0 | <https://github.com/lisa-analysis-tools/LATW> |
| lisatools | Apache-2.0 | <https://github.com/lisa-analysis-tools/lisa-analysis-tools> |
| GPUBackendTools | Apache-2.0 | <https://github.com/lisa-analysis-tools/GPUBackendTools> |
| Eryn | Apache-2.0 | <https://github.com/lisa-analysis-tools/Eryn> |
| GBGPU | Apache-2.0 | <https://github.com/lisa-analysis-tools/GBGPU> |
| **BBHx** | **GPL-3.0-or-later** | <https://github.com/lisa-analysis-tools/BBHx>, and `BBHx-source.tar.gz` in this image |
| phentax | MIT | <https://github.com/asantini29/phentax> |
| FastEMRIWaveforms | MIT | <https://github.com/lisa-analysis-tools/FastEMRIWaveforms> |

The text of Apache-2.0 is in `LICENSE`. The texts of the others are in the folders `*.dist-info` (see below).

BBHx is free software under the GNU General Public License. Whoever passes this image on also
has to pass on its source code. It is in the image, so a copy of the whole image is enough.

## Data

No measured or simulated LISA data set is included. The tutorials make their own data.

| Files | Licence | From |
|---|---|---|
| `/home/latw/few-data`: fluxes and mode amplitudes for FastEMRIWaveforms | MIT | <https://doi.org/10.5281/zenodo.15624459> |
| `verification_binaries.csv` in lisatools | CC BY 4.0 | Kupfer et al. (2024), ApJ 963, 100. The head of the file says what was changed |
| `orbit_files`, `galfor_modulation` in lisatools | Apache-2.0 | part of lisatools |

## Everything else

- **Python packages from PyPI**, listed in `requirements.txt`. Their licences are BSD, MIT,
  Apache-2.0, ISC, PSF, MPL-2.0 (certifi, fqdn, pathspec, tqdm), and that of MPICH. The texts are in
  the folders `*.dist-info` below `/opt/latw/lib/python3.12/site-packages`. Two packages come without
  the text: [chainconsumer](https://github.com/Samreay/ChainConsumer) (MIT) and
  [nvidia-ml-py](https://pypi.org/project/nvidia-ml-py/) (BSD).
- **Python and Debian 13**, from the official image `python:3.12-slim-trixie`. The licences are in
  `/usr/share/doc/*/copyright`. Debian keeps the source of every version at
  <https://snapshot.debian.org>.

There is no warranty for any of this.
