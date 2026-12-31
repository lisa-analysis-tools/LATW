# Three ways in

This page shows the three places in a global fit where your own sampler can sit. It is for
someone who has a sampler, or another package that contains one. The same small sampler goes
through all three.

The global fit is experimental, and this interface will change.

> **Code on this page.** Every block was run in this order on 30 December 2026, on a laptop CPU.

| Way | Your sampler is | Take it when |
|---|---|---|
| 1. A basic branch | a function, called at every iteration | you want a source sampled, together with the others |
| 2. The loop | the body of a `for` loop | you try things out, or your code wants to be in charge |
| 3. A full move | a class with a setup step | it needs heavy preparation, settings, its own place in the order of the moves, or several GPUs |

If you have a source but no sampler, you need none of them:
[Add a source](add_a_source.md) works without a move.

## The source and the sampler

The source is the sine wave of [Add a source](add_a_source.md).

```python
import numpy as np
from eryn.priors import UniformDistribution
from lisatools.domains import TDSettings, TDSignal

# The data grid of erebor.blank: 256 x 256 samples, 5 s apart, starting at 0.
N, DT = 256 * 256, 5.0
T = np.arange(N) * DT
GRID = TDSettings(N=N, dt=DT, t0=0.0, force_backend="cpu")


def line_template(log10_amp, f_mhz):
    phase = 2 * np.pi * f_mhz * 1e-3 * T
    xyz = [10**log10_amp * np.sin(phase + k * 2 * np.pi / 3) for k in range(3)]
    return TDSignal(np.stack(xyz), GRID)


PRIORS = {0: UniformDistribution(-23.0, -21.0),   # log10 of the amplitude
          1: UniformDistribution(2.9, 3.1)}       # frequency in mHz
TRUTH = np.array([-22.0, 3.0])
```

The sampler is one Metropolis step per walker. A *walker* is a complete state of the fit with
its own *residual*: the data minus the templates of every source.

```python
from lisatools.globalfit import branch_view

STEP = np.array([4e-3, 1e-5])                         # typical size of one step


def log_prior(x):
    return sum(float(PRIORS[i].logpdf(x[i])) for i in range(len(x)))


def metropolis(model, state):
    view = branch_view(model, state, "line")
    accepted = np.zeros(state.log_like.shape)         # [temperature, walker]
    for w in view.walkers:
        old = view.coords(w)[0]                       # the only source of this branch
        new = old + STEP * model.random.randn(2)
        if not np.isfinite(log_prior(new)):
            continue                                  # outside the prior: reject
        with view.conditional_residual(w):
            change = view.log_like(w, new) - view.log_like(w, old)
            if np.log(model.random.rand()) < change + log_prior(new) - log_prior(old):
                view.commit(w, new)
                accepted[0, w] = 1
    return state, accepted
```

The view does the bookkeeping of one branch:

| Call | What you get |
|---|---|
| `view.walkers` | the walkers to go through |
| `view.coords(w)` | a copy of the parameters, one row per source |
| `view.noise(w)` | the noise model of this walker |
| `with view.conditional_residual(w) as residual:` | the residual with the templates of this branch put back: what your source has to explain. It is a signal; `residual.arr` is the array |
| `view.log_like(w, x)` | the log-likelihood with the parameters `x`. Changes nothing |
| `view.commit(w, x)` | writes the parameters `x` and subtracts their templates |

When the `with` block ends without a commit, the old templates are subtracted again. This also
happens when your code stops with an error. So the residual always matches the parameters.

## Way 1: a basic branch

```python
from lisatools.globalfit.stock import erebor


def make_fit(folder, moves):
    fit = erebor.blank(nwalkers=4, ntemps=1, min_freq=1e-3, file_store_dir=folder,
                       make_diagnostic_plots=False)
    fit.add_branch("line", ndim=2, priors=PRIORS, signal_gen=line_template,
                   injection=TRUTH[None, :], moves=moves)
    fit.build()
    data = fit.general_info.input_data_residual_array     # all zero in a blank fit
    data.add_signal(line_template(*TRUTH).transform(data.settings))
    return fit


fit = make_fit("way_1", moves=[metropolis])
for model, state in fit.sample(iterations=20):
    print(state.log_like[0])
```

The fit calls `metropolis(model, state)` once per iteration. Afterwards it computes the stored
log-likelihood from the residuals, and the log-prior from the priors of the branches.

## Way 2: the loop

The function is called in the loop, and the move does nothing.

```python
def do_nothing(model, state):
    return state, None


fit = make_fit("way_2", moves=[do_nothing])
for model, state in fit.sample(iterations=20):
    metropolis(model, state)
```

Each step is written to the file before your loop body runs. A change that you make there is
written with the next step, and the change of the last round is not written.

The line `moves=[do_nothing]` matters: a branch that was added without `moves` is sampled by
the default move.

## Way 3: a full move

A full move has two parts. The entry in the recipe has a `setup`, which runs once when the run
is prepared. It returns the object whose `propose` runs at every iteration.

```python
from eryn.moves import Move as ErynMove
from lisatools.globalfit import Move
from lisatools.globalfit.moves import GlobalFitMove
from lisatools.utils.utility import asnumpy


class RunningMetropolis(GlobalFitMove, ErynMove):
    def __init__(self, repeats):
        GlobalFitMove.__init__(self, name="metropolis")
        ErynMove.__init__(self)
        self.repeats = repeats

    def propose(self, model, state):
        total = np.zeros(state.log_like.shape)
        for _ in range(self.repeats):
            state, accepted = metropolis(model, state)
            total += accepted
        state.log_like[:] = asnumpy(model.analysis_container_arr.likelihood(complex=False))
        return state, total


class MetropolisMove(Move):
    def __init__(self, name, repeats, **kwargs):
        super().__init__(name, **kwargs)
        self.repeats = repeats

    def setup(self, ctx):                 # ctx has the data settings, the priors, the GPUs, ...
        return RunningMetropolis(self.repeats)


fit = make_fit("way_3", moves=[MetropolisMove("metropolis", repeats=3)])
for model, state in fit.sample(iterations=10):
    pass
print(fit.list_moves())
```

Here you update `state.log_like` yourself, as the last line of `propose` does. `state.log_prior`
stays at zero unless you fill it too. `Move` also takes `every=5`, which runs the move at every
fifth iteration, and a recipe can have several stages with different moves. [Ranks and GPUs in a proposal](ranks_and_gpus.md) shows a full move that
runs on several GPUs. The view works there too, and serves the walkers of each rank.

## If your sampler is another package

It probably wants plain NumPy arrays. Ask for a copy, which is yours to keep and to change, and
which is in the memory of the computer when the fit runs on a GPU:

```python
run = make_fit("arrays", moves=[do_nothing]).prepare()
view = branch_view(run.model, run.state, "line")

with view.conditional_residual(0, copy=True) as residual:
    r = residual.arr                                  # [channel, frequency layer, time]
inverse_noise = asnumpy(view.noise(0).invC)           # [channel, channel, frequency layer, time]

without = -0.5 * np.einsum("iab,ijab,jab->", r, inverse_noise, r)
print(without, view.log_like(0, view.coords(0)))      # log-likelihood without and with the source
```

Hand `r` and `inverse_noise` to the package, and give its answer to `view.commit(0, x)`. This
goes in the place of the Metropolis step above, in any of the three ways.

## Changing the residual before the loop starts

Suppose you know one signal in the data and want it gone before the first iteration. Prepare
the run, change the residuals, then loop:

```python
known = line_template(-21.5, 5.0)                     # a signal that is not in the fit

fit = make_fit("adjusted", moves=[metropolis])
data = fit.general_info.input_data_residual_array
data.add_signal(known.transform(data.settings))       # here it is part of the data

run = fit.prepare()                                   # nothing is sampled yet
print(run.state.log_like[0])                          # very low: nothing explains the signal

aca = run.model.analysis_container_arr                # one residual per walker
aca.add_signal_to_residual([known.transform(aca.settings)] * len(aca))

for model, state in run.sample(iterations=20):
    print(state.log_like[0])
```

**Mind the name.** `add_signal_to_residual` adds a signal to the *model*, so it *subtracts* the
signal from the residual: residual = data − signals. `remove_signal_from_residual` puts it back.
Pass one template per walker, or name the walkers with `data_index=[0, 2]`.

`run.model` and `run.state` are the objects that the loop hands you. So you can also call
`branch_view(run.model, run.state, "line")` here, for example to choose the starting points.

What happens when:

```
run = fit.prepare()              residual = data − templates of all branches at the start
aca.add_signal_to_residual(...)  residual = residual − your template
run.sample(...) starts           the log-likelihood is computed from the residual
iteration 1                      the moves run, and the step is written to the file
    your loop body               a change made here is written with iteration 2
iteration 2                      ...
```

What lasts, and for how long:

| You change | It lasts | In the file |
|---|---|---|
| a residual, before the loop or in it | as long as the run is in memory | never. The log-likelihoods in the file include it |
| parameters, with `view.commit` in the loop | as long as the run is in memory | with the next step |
| anything after the last round of the loop | until the next `run.sample(...)`, which goes on from there | with the first step of that loop |

**After a restart** the script runs from the top. `prepare()` takes the last parameters from the
file and makes the residuals again from the data and the templates of the branches. It does not
know about your known signal. So keep the lines between `prepare()` and `run.sample()` in the
script: they do the same change again.

**With `store=False`** no step is written. Everything above holds while the run is in memory,
and a restart begins at the starting points.

`prepare()` in other situations:

- *After `fit.build()`*, as above, it uses what was built, with your changes of the data.
- *Called a second time*, it starts again from the data and the file. The first run is closed,
  and its changes are gone.
- *Followed by `fit.sample()` or `fit.run()`* in place of `run.sample()`, it leads to an error:
  they would prepare again and drop your changes.
- *Under several MPI ranks* it stops with an error. There, take the signal out of the data
  before the fit gets them.

## What your sampler promises

1. The residual of every walker matches the parameters you return. The view takes care of it.
2. You change your own branch only.
3. A step leaves the posterior unchanged, as in any Markov chain. A sampler that keeps adapting,
   or that remembers things between calls, is yours to justify. What it remembers is also lost
   at a restart.

## Limits today

- The view serves branches that you added with a `signal_gen`. It refuses the noise and the
  stock sources (galactic binaries, massive black holes, EMRIs, stellar-mass binaries), which
  keep more numbers than it writes.
- It reads and writes the coldest temperature only.
- Ways 1 and 2 work in one process. Under several MPI ranks the view stops with an error, except
  in a full move that runs on every rank.
