# Troubleshooting

Look for the message you got. If it is not here, look at the [Known issues](../about/known_issues.md),
then open an [issue](https://github.com/lisa-analysis-tools/lisa-analysis-tools/issues). Paste the
output of the following block, and the last 30 lines of the error.

```python
import platform, sys
import lisatools

print("lisatools", lisatools.__version__, "from", lisatools.__file__)
print("Python", sys.version.split()[0], "on", platform.platform())
print({name: lisatools.has_backend(name) for name in ("cpu", "cuda12x", "cuda13x")})
```

## Installing and importing

**`module 'lisatools' has no attribute 'get_backend'`, or an import that finds nothing.**
The unrelated package `lisatools` is installed. Remove it, and install this one again, because the
two write into the same folder:

```sh
pip uninstall lisatools lisaanalysistools
bash LISAanalysistools/install.sh
```

**The import stops with `Illegal instruction`.**
The released version 1.2.8 runs only on processors with AVX-512. Build from source.

**`... is needed here and could not be imported. Install it with: pip install "lisaanalysistools[gb]"`.**
An optional package is missing. The message names the *extra* that installs it. If you installed from
source, install the package itself, for example `pip install astropy`.

**The compilation stops at LAPACKE.**
The library is missing in the environment, or the environment is not active. Create it with the
`conda create` line of [Install](install.md), which includes `pkgconfig` and `liblapacke`. As a last
resort, let the build download its own copy: `GBT_LAPACKE_FETCH=ON bash LISAanalysistools/install.sh`.

**`could not fast-forward ... to origin/dev`.**
You changed one of the folders, and the script does not overwrite your work. Save your changes on a
branch of your own, or set `GIT_PULL=0`.

**`this GBGPU backend was built with -DGBGPU_WITH_SHAREDMEM=OFF`.**
The older kernels for galactic binaries were left out. `GBXYZTDIWaveform` needs them. On a computer
with `nvcc` the script leaves them out by default:

```sh
GBGPU_WITH_SHAREDMEM=ON bash LISAanalysistools/install.sh
```

**`EMRI waveforms need FastEMRIWaveforms built from the branch 'gpu_backend'`.**
The version on PyPI does not have what lisatools uses. Run `install.sh` without `SKIP_FEW=1`.

**`Backend 'lisatools_cuda12x' is unavailable`.**
Read the lines above it: they say whether the GPU code, CuPy or the CUDA libraries are missing. Also
check that `nvidia-smi` shows the same CUDA version.

## Running

**The process is killed, or the notebook says that the kernel died.**
There was not enough memory. Use the coarse orbit grid of [Install](install.md#a-laptop-with-8-gb), and
read [Memory and scaling](../concepts/memory.md).

**JAX computes with 32-bit numbers in my own code.**
lisatools changes the settings of JAX only when it uses JAX itself. Call
`lisatools.jax.configure_jax()` before your first JAX computation.

**`nanobind: leaked ... instances` when Python ends.**
Harmless. Python ended before some compiled objects were deleted.

**`The following constants differ between lisaconstants and the version of astropy`.**
Harmless here. `pip install astropy==7.2.0` takes the message away.

**The SNR is far too large.**
Your grid begins at f = 0, where the noise model goes to zero. Give the grid a `min_freq`, for example
0.1 mHz.

**`min_freq=... resolves to WDM layer 1 ...`.**
The lowest frequencies of your fit touch the first layer of the wavelet grid, where the noise model
has no finite value. Raise `min_freq` to the value in the message. This matters most if you also fit the
noise.

## Global fit

**`KeyError` with the name of your branch, from `add_branch` or `build`.**
Priors with names need a container: `priors=ProbDistContainer({"f_mhz": ...})`, from `eryn.priors`. A
bare dictionary works with the keys 0, 1, 2, and then the parameters have no names in the output.

**A new run goes on from an old one.**
A fit that finds a store in its folder continues it. Give each run its own `file_store_dir`.

**A store is refused because its settings differ.**
The fit was started with other settings, or with an older version whose defaults were different.
Finish a run with the version that started it.

**The log-likelihood starts very low, or at minus infinity.**
The template and the data do not agree, or a starting point is outside the priors.
[Add a source](../howto/add_a_source.md), step 3, has a test for it: at the true values, and without
noise, the log-likelihood must be zero.

**`fit.run()` cannot import `mpi4py`, or does not find an MPI library.**
Use `fit.sample()`, which needs neither, or install `mpi4py` ([Install](install.md#several-processes)).
