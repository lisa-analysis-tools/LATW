# Add a source

This page takes you from a function that returns a template to a running fit. It is for a
physicist with a waveform. You need no knowledge of the engine.

The global fit is experimental, and this interface will change.

> **Code on this page.** Every block was run in this order on 30 December 2026, on a laptop CPU.

## What you need

| You bring | It is |
|---|---|
| a template function | takes your parameters, returns a signal in the TDI channels X, Y, Z |
| priors | one distribution per parameter |
| a starting point | parameters near the source |

You do not need a sampler. If you have one, see [Three ways in](three_ways_in.md).

In the global fit, a source type is called a *branch*. Each *walker* is a complete state of the
fit with its own *residual*: the data minus the templates of every source.

## 1. The template

The example is a sine wave with a fixed starting phase. It has no LISA response, so it is not a
real source.

```python
# line_source.py
import numpy as np
from eryn.priors import ProbDistContainer, UniformDistribution
from lisatools.domains import TDSettings, TDSignal

# The data grid of erebor.blank: 256 x 256 samples, 5 s apart (3.8 days), starting at 0.
N, DT = 256 * 256, 5.0
T = np.arange(N) * DT
GRID = TDSettings(N=N, dt=DT, t0=0.0, force_backend="cpu")


def line_template(log10_amp, f_mhz):
    phase = 2 * np.pi * f_mhz * 1e-3 * T
    xyz = [10**log10_amp * np.sin(phase + k * 2 * np.pi / 3) for k in range(3)]
    return TDSignal(np.stack(xyz), GRID)          # shape (3, N)


PRIORS = ProbDistContainer({"log10_amp": UniformDistribution(-23.0, -21.0),
                            "f_mhz": UniformDistribution(2.9, 3.1)})
```

The names in `PRIORS` are the names of the parameters in the output. Their order is the order of the
arguments of the template.

You can return a time-domain, frequency-domain or wavelet signal (`TDSignal`, `FDSignal`,
`WDMSignal`). The fit transforms it to the domain of the data. The number of samples, the
spacing and the start time must match the data.

For a real source, start from h₊ and h×. `lisatools.response.ResponseWrapper` turns them into
X, Y, Z; LATW tutorial 05 shows how. Tutorial 06 shows the built-in sources.

## 2. Build the fit

```python
from lisatools.globalfit.stock import erebor

TRUTH = np.array([-22.0, 3.0])


def make_fit(folder):
    fit = erebor.blank(nwalkers=4, ntemps=1, min_freq=1e-3, file_store_dir=folder,
                       make_diagnostic_plots=False)
    fit.add_branch("line", ndim=2, priors=PRIORS, signal_gen=line_template,
                   injection=TRUTH[None, :])      # start close to here
    fit.build()

    # The blank fit has data that are all zero. Add the signal we want to find.
    data = fit.general_info.input_data_residual_array
    data.add_signal(line_template(*TRUTH).transform(data.settings))
    return fit
```

`signal_gen` is the template function. The fit calls it to subtract your source from the
residuals, at the start and after every change of the parameters.

`injection` gives the starting point, one row per source. Leave it out to start from the prior.
For several sources of the same kind, pass `nleaves_max=2` and two rows.

`include_noise=True` in `erebor.blank` adds simulated instrument noise. To use your own data,
pass `data_processor_class=UserDataProcessor`; the docstring of
`lisatools.globalfit.stock.erebor.variants.blank` has an example.

## 3. Check before you sample

Start exactly at the true values and look at the fit before the first iteration. The residual is
then empty, so **every log-likelihood must be zero**, up to rounding. If it is not, the template
and the data do not agree: look at the grid, the units and the start time.

```python
import os

os.environ["LINE_START_FACTOR"] = "0"             # branch name in capitals: start at the injection
run = make_fit("check_run").prepare()             # everything is ready, nothing is sampled
print(run.state.log_like[0])                      # four zeros
del os.environ["LINE_START_FACTOR"]               # back to a small scatter around it
```

## 4. Run

This takes about a minute.

```python
fit = make_fit("line_run")
chain = []
for model, state in fit.sample(iterations=100, store=False):
    chain.append(state.branches["line"].coords[0, :, 0].copy())     # [walker, parameter]
chain = np.array(chain[10:])                      # leave out the beginning
print(chain.mean(axis=(0, 1)), chain.std(axis=(0, 1)))
```

The chain should sit at the true values, -22 and 3 mHz, with a spread of
about 0.0035 in the first parameter and 6.5e-6 mHz in the second.

Without `store=False`, each iteration is also written to a file, the *store*:

```python
import lisatools

fit = make_fit("stored_run")
for model, state in fit.sample(iterations=3):
    pass

run = lisatools.open_store(fit.general_info.main_file_path)
print(run["line"].samples())                      # one row for each iteration and walker
```

With a longer run, `corner.corner(run["line"].samples(discard=10)[["log10_amp", "f_mhz"]])` plots the
posterior (`pip install corner`). [Read the output of a fit](read_a_store.md) has the rest.

Use a new folder for each new run. A fit that finds an earlier run in its folder continues it.

## What samples your source

You named no move, so the fit uses its default, `SliceMove`. It has no settings. At each
iteration it updates every source of every walker once per parameter, by slice sampling: it
draws a new point on a line through the present one, among the points that are probable enough.
The lines follow the differences between the walkers, which adapts them to the shape and the
size of your posterior.

It suits a smooth posterior with a handful of parameters and one or a few sources. It is a
sampler, not a search: started far away, it may never find the source. Points where your
template function fails should raise `lisatools.utils.exceptions.WaveformDomainError`; they are
then rejected.

To use your own sampler, pass `moves=[...]`. [Three ways in](three_ways_in.md) shows how, and
also how to change the residual before the first iteration.

## What is awkward today

- **The template cannot ask the fit for its grid.** It is handed over before the fit is built,
  so the grid is written out twice, here in `N` and `DT`.
- **The default move and your functions have no temperature ladder.** All temperatures share one
  residual per walker, so use `ntemps=1`.
- **The number of sources is fixed for the default move.** A changing number needs a move of
  your own.
- **Two similar names have opposite signs.** On one walker's container, `add_signal_to_data`
  adds. On the array of all walkers, `add_signal_to_residual` *subtracts* the template.
- **With several MPI ranks, a function sees only some walkers,** and the default move stops with
  an error. Use one process and `fit.sample()`. See
  [Ranks and GPUs in a proposal](ranks_and_gpus.md).
- **Branches must be added before the run starts.** Moves can be added while it is running.
- **Nothing checks your branch for you yet,** beyond the test in step 3.

## When this is not enough

For a source that needs temperature ladders, its own stored quantities, or proposals shaped by
the information matrix, use the machinery that the massive black holes and EMRIs use. You
write a settings class, a small state class and a move built on `SingleSourcePEBuilder`. LATW
tutorial 02, sections 5.1 to 5.3, does this from start to finish and has been run. The page
"Stock global fits: stages vs. moves" explains stages, moves and their order.

If you would like your source to become part of lisatools, open an issue before you start.
