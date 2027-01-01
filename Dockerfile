# The workshop environment: every tutorial, on the CPU, without a compiler.
#
#   docker build -t latw .                       everything
#   docker build -t latw:small --target small .  without the 5.1 GB file that EMRIs need
#
# What is inside: container/pins.txt          the commits of the LISA packages
#                 container/requirements.txt  everything from PyPI
#                 container/NOTICE.md         the licences
# How to use it:  INSTALL.md
#
# It builds for linux/amd64 and linux/arm64. No measured or simulated LISA data set is
# included; the tutorials make their own synthetic data.

ARG PYTHON_IMAGE=python:3.12.16-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

# ---- compile the family; nothing of this stage is kept but /opt/latw ----
FROM ${PYTHON_IMAGE} AS build

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential ca-certificates gfortran git liblapacke-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/latw
ENV PATH=/opt/latw/bin:$PATH PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1

COPY container/requirements.txt container/build-tools.txt /container/
RUN pip install --no-deps -r /container/requirements.txt \
    && pip install -r /container/build-tools.txt

COPY container/pins.txt container/build_family.sh /container/
RUN bash /container/build_family.sh /src \
    && pip uninstall -y -r /container/build-tools.txt \
    && pip check \
    && git -C /src/BBHx archive --prefix=BBHx/ -o /BBHx-source.tar.gz HEAD

# ---- the image without the large EMRI file ----
FROM ${PYTHON_IMAGE} AS small

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgfortran5 liblapacke \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash latw \
    && install -d -o latw -g latw /home/latw/LATW

COPY --from=build /opt/latw /opt/latw
# The licences. BBHx is under the GPL: its source has to be passed on together with the image.
COPY container LICENSE /usr/share/doc/latw/
COPY --from=build /BBHx-source.tar.gz /usr/share/doc/latw/
LABEL org.opencontainers.image.title="LISA Analysis Tools Workshop" \
      org.opencontainers.image.description="The tutorials of LISA Analysis Tools with everything they need, for the CPU" \
      org.opencontainers.image.source="https://github.com/lisa-analysis-tools/LATW" \
      org.opencontainers.image.licenses="Apache-2.0 AND GPL-3.0-or-later AND MIT"
ENV PATH=/opt/latw/bin:$PATH \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    JAX_PLATFORMS=cpu \
    FEW_FILE_DOWNLOAD_DIR=/home/latw/few-data

USER latw
WORKDIR /home/latw/LATW

# Data files of FastEMRIWaveforms, from Zenodo or the Black Hole Perturbation Toolkit
# (no account needed): all but the large one, 126 MB. FEW checks their checksums.
RUN mkdir -p "$FEW_FILE_DOWNLOAD_DIR" \
    && for try in 1 2 3; do \
           FEW_DISABLED_TAGS=high_memory few_files fetch --skip-disabled && break; \
           [ "$try" -lt 3 ] && sleep 20 || exit 1; \
       done
# Nothing is downloaded behind the user's back: without the large file, a cell with an
# EMRI stops with an error.
ENV FEW_FILE_ALLOW_DOWNLOAD=no

# Fails here if a library is missing. Also makes the table that every fit with galactic
# binaries looks up, which takes half a minute.
RUN python -c "import bbhx, eryn, few, gbgpu, gpubackendtools, jax, phentax; \
[gpubackendtools.get_backend(p + '_cpu') for p in ('gbt', 'lisatools', 'bbhx', 'gbgpu', 'few')]; \
from mpi4py import MPI; \
import lisatools.globalfit.stock.erebor; \
from lisatools.wdm_lookup_store import resolve_gb_lookup_table; \
print(resolve_gb_lookup_table())"

COPY --chown=latw:latw tutorials ./tutorials/

EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]

# ---- everything: adds the mode amplitudes of EMRIs around spinning black holes ----
FROM small AS full
RUN for try in 1 2 3; do \
        FEW_FILE_ALLOW_DOWNLOAD=yes few_files fetch && break; \
        [ "$try" -lt 3 ] && sleep 20 || exit 1; \
    done
# The checksums were verified above; checking 5.1 GB again in every session takes long.
ENV FEW_FILE_INTEGRITY_CHECK=never
