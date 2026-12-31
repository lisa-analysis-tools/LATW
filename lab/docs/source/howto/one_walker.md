# Fit with blocks and one walker

`SingleWalkerTestGlobalFit` is a small global fit **for tests, not for results**. You write each
part of the model as a *block*: a signal, the noise, or both. The fit goes round the blocks. Each
one gets the data minus the signals of all the others, takes its sampling step, and gives back its
new state.

There is one walker, so nothing tells you whether the chain has reached the right place. The last
part of the example shows how that looks. For results, use a fit with several walkers and
temperatures: start with [Add a source](add_a_source.md) and [Three ways in](three_ways_in.md).

It is useful to

- try a new sampler or a new model together with an unknown noise level, in a few seconds;
- run a block that was written for [enchilada](https://github.com/nsgs-analysis-center/enchilada),
  whose design this is (Aaron Johnson). See the last section.

[Tutorial 11](https://github.com/lisa-analysis-tools/LATW/blob/dev/tutorials/11_BlocksAndOneWalker.ipynb)
of the workshop does the same with a galactic binary in LISA noise.

Like the global fit itself, this is experimental, and the names may still change.

> **Code on this page.** The blocks below are run in this order by a test
> (`tests/test_page_one_walker.py`).

## What a block gets and gives

A block is an object with two attributes and three methods:

| | |
|---|---|
| `name` | a text |
| `role` | `"signal"` or `"noise"`; a noise block may give a signal too |
| `initial_sample(residual, noise, *, rng)` | returns the first state |
| `sample(residual, noise, current, *, rng)` | returns the next state |
| `state_from_parameters(parameters, reference)` | returns the state with these parameters, without sampling |

- `residual` is the data minus the signals of the *other* blocks: a `WDMSignal`, on the wavelet grid
  of the fit.
- `noise` is a `SensitivityMatrix`: the variance of each wavelet coefficient, and the covariance
  between channels. A signal block gets the whole noise. A noise block gets the sum of the other
  noise blocks, or `None` if there are none.
- `current` is the state that the block gave back last time.
- `rng` is a NumPy random generator. Take all random numbers from it: then the seed of the fit
  repeats the run.
- A state is a `BlockState(parameters, template, noise)`: a dictionary of numbers or arrays, the
  signal, and for a noise block the noise matrix. The signal may also be a `TDSignal` or an
  `FDSignal`.

You may change everything that your block gets. They are copies.

## A complete example

The data are a sine wave in white noise. The noise block draws the variance of the noise directly.
The signal block takes five Metropolis steps in amplitude and frequency.

```python
import numpy as np
from lisatools.diagnostic import inner_product
from lisatools.domains import TDSettings, TDSignal
from lisatools.globalfit.singlewalker import BlockState, SingleWalkerTestGlobalFit
from lisatools.sensitivity import SensitivityMatrix

NF, NT, DT = 64, 64, 10.0                         # 4096 samples, 10 s apart
T = np.arange(NF * NT) * DT
GRID = TDSettings(N=T.size, dt=DT, t0=0.0, force_backend="cpu")
DATA = 0.5 * np.sin(2 * np.pi * 4e-3 * T) + np.random.default_rng(3).normal(0, 0.7, T.size)


class WhiteNoise:
    name, role = "noise", "noise"

    def state_from_parameters(self, parameters, reference):
        grid = reference.settings
        level = parameters["variance"] * DT       # the variance of a wavelet coefficient
        return BlockState(parameters, noise=SensitivityMatrix(
            grid, np.full((1, 1, *grid.basis_shape_active), level)))

    def initial_sample(self, residual, noise, *, rng):
        return self.state_from_parameters({"variance": rng.uniform(0.1, 1.0)}, residual)

    def sample(self, residual, noise, current, *, rng):
        half_power = 0.5 * np.sum(residual.arr**2) / DT
        return self.state_from_parameters({"variance": half_power / rng.gamma(T.size / 2)}, residual)


class SineWave:
    name, role = "sine", "signal"

    def state_from_parameters(self, parameters, reference):
        wave = parameters["amplitude"] * np.sin(2e-3 * np.pi * parameters["f_mhz"] * T)
        return BlockState(parameters, TDSignal(wave[None], GRID).transform(reference.settings))

    def initial_sample(self, residual, noise, *, rng):
        return self.state_from_parameters(
            {"amplitude": rng.uniform(0, 1), "f_mhz": rng.uniform(3.97, 4.03)}, residual)

    def sample(self, residual, noise, current, *, rng):
        now = self.log_like(current, residual, noise)
        for _ in range(5):
            new = {"amplitude": current.parameters["amplitude"] + 0.02 * rng.normal(),
                   "f_mhz": current.parameters["f_mhz"] + 3e-4 * rng.normal()}
            if not (0 < new["amplitude"] < 1 and 3.97 < new["f_mhz"] < 4.03):
                continue                          # outside the prior
            proposed = self.state_from_parameters(new, residual)
            then = self.log_like(proposed, residual, noise)
            if np.log(rng.uniform()) < then - now:
                current, now = proposed, then
        return current

    @staticmethod
    def log_like(state, residual, noise):
        h = state.template
        return inner_product(h, residual, psd=noise) - 0.5 * inner_product(h, h, psd=noise)


fit = SingleWalkerTestGlobalFit(DATA, DT, nf=NF, seed=5, file_store_dir="one_walker")
fit.add_block(WhiteNoise())
fit.add_block(SineWave())
fit.run(200)
print(fit.states["sine"].parameters)
```

```text
{'amplitude': 0.4892245364036117, 'f_mhz': 3.9997292958683954}
```

`DATA` has the shape `(channels, samples)`, or `(samples,)` for one channel, and the number of
samples must be `nf` times an even number. `nf` is the number of frequency layers of the wavelet
grid. `add_block(..., fixed=True)` keeps the first state of a block. Without a noise block, the
noise is the fixed instrument noise of `erebor.blank`, which needs three channels.

With `fit.sample(200)` you write the loop yourself. Between two cycles you can look at everything:

```python
for model, state in fit.sample(100):
    pass
print("log-likelihood", float(state.log_like[0, 0]))
print("residual", fit.residual())
print("signal", fit.contribution("sine"))
print("noise", fit.covariance.sens_mat.shape)
```

If a block raises an error, the whole cycle is undone, also the random numbers that it used.

The parameters are in an ordinary store, which [Read the output of a fit](read_a_store.md)
explains; the signals and the noise matrices are not stored. The same script with the same
`file_store_dir` goes on from the last cycle. For a fit with other blocks or other data, choose
another folder. A block with the name of a ready-made branch, such as `gb`, `mbh` or `psd`, is stored
as `gb_block` and so on.

```python
import lisatools

run = lisatools.open_store(fit.general_info.main_file_path)
print(run["sine"].samples(discard=100).describe())
```

## What one walker does not tell you

Here is the same fit with four seeds:

```python
for seed in range(3, 7):
    again = SingleWalkerTestGlobalFit(DATA, DT, nf=NF, seed=seed, file_store_dir=f"seed_{seed}")
    again.add_block(WhiteNoise())
    again.add_block(SineWave())
    f_mhz = []
    for model, state in again.sample(200):
        f_mhz.append(again.states["sine"].parameters["f_mhz"])
    print(f"seed {seed}: {np.mean(f_mhz[100:]):.4f} +- {np.std(f_mhz[100:]):.4f} mHz, "
          f"log-likelihood {state.log_like[0, 0]:.0f}")
```

```text
seed 3: 4.0190 +- 0.0013 mHz, log-likelihood -5752
seed 4: 4.0292 +- 0.0005 mHz, log-likelihood -5739
seed 5: 3.9998 +- 0.0002 mHz, log-likelihood -5311
seed 6: 3.9998 +- 0.0002 mHz, log-likelihood -5312
```

The true frequency is 4 mHz. The chains with the seeds 3 and 4 are stuck at a wrong one. Each of
them looks finished: it is steady and has a small spread. Only the comparison with the others shows
that something is wrong. So run more than one seed, also in a test. A fit with several walkers makes
this comparison all the time.

## On a GPU

Set `use_gpu=True`. The arrays that your blocks get, `residual.arr` and `noise.sens_mat`, are then
CuPy arrays, and so must be the arrays that they give back; `residual.xp` is NumPy or CuPy. `DATA`
may be either.

## Blocks written for enchilada

A block of [enchilada](https://github.com/nsgs-analysis-center/enchilada) runs here without a
change, next to blocks of the kind above. Install the package with
`pip install "enchilada>=0.4,<0.5"`. `EnchiladaOrchestrator` is a second name for the same class,
and `add` one for `add_block`. Here `observed` is an `L1Data` object of enchilada, and
`their_noise` and `their_sine` are two of its blocks:

```py
from lisatools.globalfit.singlewalker import EnchiladaOrchestrator

fit = EnchiladaOrchestrator(
    np.stack([observed.channel_data[name] for name in observed.channel_names]), observed.dt,
    t_start=observed.t0, channels=observed.channel_names, nf=NF, seed=1, file_store_dir="theirs")
fit.add(their_noise, data_domain="time")
fit.add(their_sine, data_domain="frequency")
fit.run(100)
print(fit.states["sine"].parameters)
```

`data_domain` is the domain in which the block wants its data: `"time"` (the default),
`"frequency"` or `"wdm"`. The blocks get `L1Data` and `Covariance` objects in the memory of the
host, also when the fit runs on a GPU. With the same blocks and the same seed, the parameters of
every cycle are those of enchilada's `Wheel` 0.4, to rounding.

Some things are different from the `Wheel`:

- The first states are drawn when the fit starts, not when a block is added.
- A cycle counts as a whole. If a block raises, the updates of the blocks before it are undone too.
- The output is one store of lisatools. It has a row for every cycle, but none for the first state.
  A second run with the same folder goes on from it.
- `residual()`, `covariance` and `contribution()` give objects of lisatools, on the wavelet grid.
- A block with a wavelet grid of its own, or with noise that is correlated between pixels
  (`BlockTridiagonalCovariance`), is not supported.
- Without a noise block there is still noise: the fixed instrument noise of `erebor.blank`.
- The `L1Data` have no orbit, and their `physical_observable` is always `"fractional_frequency"`.
