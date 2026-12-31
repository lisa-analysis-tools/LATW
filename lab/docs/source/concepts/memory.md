# Memory and scaling

How much memory a global fit takes, what it grows with, and what you can do about it. It is for
someone who plans a fit that is larger than the [Quickstart](../start/quickstart.md).

## The rule

> memory ≈ number of walkers × what is stored for each walker × length of the data

A *walker* is one complete, independent state of the fit: parameters for every source, and its own
residual (the data minus all its templates).

## Why several walkers

One walker is allowed, but it cannot tell you whether the fit is right. In a global fit, the mistake
of one source goes into the residual that all others are fitted to. From inside one chain, a wrong
solution that has settled looks like a converged one. Several walkers, each with its own residual,
disagree where something is wrong. Their spread also carries the uncertainty of the subtracted
sources into everything else.

So lisatools keeps a residual and a noise model for every walker. This has its price in memory.

## What is stored

| What | Once per | Grows with |
|---|---|---|
| the residual: 3 numbers for each pixel of the wavelet grid | walker | length of the data, width of the frequency band |
| the noise: 19 numbers per pixel (the covariance of X, Y, Z, its inverse, its determinant) | walker | the same |
| the data | process | the same |
| the windows in which galactic binaries are sampled: a narrow band of the residual, with a copy for the templates | temperature, walker and frequency band | length of the data |
| tables: the F-statistic grid that proposes new binaries, lookup tables for the waveforms | GPU | their own settings |

Three rules follow from it, and the built-in moves keep them:

- **No full-size array for each source.** The template of a source is made from its parameters when it
  is needed. Thousands of stored templates would not fit.
- **Galactic binaries use narrow windows.** With many temperatures and bands the windows still
  take much more than the residuals. A setting says how many of them a GPU holds at once
  (`gb.n_subbands`). Fewer windows take less memory and more time: this is how longer data are made to
  fit.
- **What does not depend on the walker is stored once.**

If you write a [source or sampler](../howto/three_ways_in.md) of your own, keep to them. One array of
the full size per source and walker is fine for one or two sources, and too much for a population.

## Measured on a laptop

A fit without sources, `erebor.blank`, with frequencies from 1 to 25 mHz. The number is the most
memory that the whole Python process had at any time.

| Walkers | 121 days of data | 243 days |
|---|---|---|
| 1 | 0.9 GB | 1.5 GB |
| 4 | 1.5 GB | 2.6 GB |
| 8 | 2.1 GB | |
| 16 | 3.2 GB | |

So each walker adds about 0.17 GB for 121 days, and twice as much for twice the data. About half of
it is the residual and the noise; the rest are copies made while the run is prepared. (A Mac with
8 GB, December 2026. macOS compresses memory when it runs short: a second run gave up to a quarter
less. The larger number is shown.)


To see what one walker takes with your own grid, before you start a long run:

```python
from lisatools.globalfit.stock import erebor

fit = erebor.blank(nwalkers=2, ntemps=1, nf=512, nt=1024, min_freq=1e-3, max_freq=25e-3,
                   file_store_dir="memory_check", make_diagnostic_plots=False)
walker = fit.prepare().model.analysis_container_arr[0]

noise = walker.sens_mat
residual_mb = walker.data_res_arr.arr.nbytes / 1e6
noise_mb = sum(a.nbytes for a in (noise.sens_mat, noise.invC, noise.detC)) / 1e6
print(f"each walker: {residual_mb:.1f} MB for the residual, {noise_mb:.1f} MB for the noise")
```

The data have `nf` × `nt` samples, `dt` seconds apart. While a run is prepared it holds copies, so
allow twice as much.

Other things that take memory:

| What | Measured |
|---|---|
| `import lisatools` | 0.2 GB |
| the default orbits, `EqualArmlengthOrbits()` | 2.2 GB more |
| the same with `dt=600.0, linear_interp_setup=False` | 0.2 GB more |
| a small fit of galactic binaries from start to finish, on a GitHub machine | 2.1 GB |
| the amplitudes for EMRIs | a file of 5.1 GB, loaded completely |

## Large fits

With nine months of data, all source types and four walkers, one walker on each GPU, 35 to 51 GB per
GPU have been recorded on the node where the run is directed. Most of it is the grid from
which new galactic binaries are proposed, and the windows in which they are sampled.

What an additional walker costs depends on the layout:

- **One walker per GPU:** one more GPU.
- **Several walkers on one GPU:** they share the windows. The run needs more memory, or more time.

If a run does not fit:

1. Make the grid of the orbits coarser (table above).
2. Lower `gb.n_subbands`.
3. Narrow the band with `min_freq` and `max_freq`, if your sources allow it.
4. Use fewer walkers, but keep at least two.

There is no table yet that gives the memory for every configuration. If you measure one, we are glad
to add it.
