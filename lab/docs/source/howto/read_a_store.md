# Read the output of a fit

A global fit writes one file, its *store*, with the name `<something>_testing.h5`. This page is for
somebody who has such a file, perhaps from a colleague, and wants to look at the results. You need
neither the data nor the computer that the fit ran on, and you need not know how the file is
organised.

```python
import lisatools

run = lisatools.open_store("my_run_testing.h5")
```

`lisatools.open_store` is experimental, like the global fit itself, and may still change.

> **Code on this page.** The blocks below are run in this order by a test
> (`tests/test_page_read_a_store.py`). The first one makes a small store with a fit of about one
> minute. Your numbers will differ a little from the ones shown.

## What you need

```bash
pip install "lisaanalysistools[globalfit]"
```

Tables come back as [pandas](https://pandas.pydata.org) data frames. The figures also need
`matplotlib`, and the physical parameters of galactic binaries need `gbgpu`: write
`[globalfit,gb,plot]` to have everything.

## A store to practise on

Skip this step if you have a file. The fit below looks for three things in six hours of simulated
data: the level of the instrument noise, the foreground of unresolved galactic binaries, and a sine
wave that stands for a source. How to add a source is explained in
[Add a source](add_a_source.md).

```python
import numpy as np
from eryn.priors import ProbDistContainer, UniformDistribution
from lisatools.detector import EqualArmlengthOrbits
from lisatools.domains import TDSettings, TDSignal
from lisatools.globalfit.stock import erebor

N, DT = 64 * 64, 5.0                              # 4096 samples, 5 s apart
T = np.arange(N) * DT
GRID = TDSettings(N=N, dt=DT, t0=0.0, force_backend="cpu")
TRUTH = np.array([-21.5, 4.0])


def line(log10_amp, f_mhz):
    phases = 2 * np.pi * (1e-3 * f_mhz * T + np.arange(3)[:, None] / 3)
    return TDSignal(10**log10_amp * np.sin(phases), GRID)


def line_move(model, state):
    accepted = np.zeros(state.log_like.shape, dtype=bool)
    for w, residual in enumerate(model.analysis_container_arr):
        now = state.branches["line"].coords[0, w, 0]
        new = now + np.array([5e-3, 3e-4]) * model.random.randn(2)
        before = residual.likelihood(complex=False)
        residual.add_signal_to_data({"line": now.copy()})
        residual.subtract_signal_from_data({"line": new})
        if np.log(model.random.rand()) < residual.likelihood(complex=False) - before:
            now[:] = new
            accepted[0, w] = True
        else:
            residual.add_signal_to_data({"line": new})
            residual.subtract_signal_from_data({"line": now.copy()})
    return state, accepted


fit = erebor.noise_only_lite(data_mode="synthetic", file_store_dir="practice",
                             base_file_name="small", make_diagnostic_plots=False)
fit.general.nf = fit.general.nt = 64
fit.general.min_freq = 2e-3                       # without the lowest layer, which has no noise model
fit.general.orbits = fit.general.gpu_orbits = EqualArmlengthOrbits(dt=600.0)
fit.general.unequal_arm = False                   # three arms of one constant length
fit.psd.log_sampling = True
fit.add_branch("line", ndim=2, signal_gen=line, injection=TRUTH[None, :], moves=[line_move],
               priors=ProbDistContainer({"log10_amp": UniformDistribution(-23.0, -20.0),
                                         "f_mhz": UniformDistribution(3.0, 5.0)}))
fit.build()
data = fit.general_info.input_data_residual_array
data.add_signal(line(*TRUTH).transform(data.settings))
for model, state in fit.sample(iterations=300):
    pass
```

## 1. Open it

```python
import lisatools

run = lisatools.open_store("practice/small_testing.h5")
print(run)
```

```text
Global fit practice/small_testing.h5
300 iterations, 4 walkers

branch    sources          parameters  temperatures
psd       1                2           2
galfor    1                5           2
line      1                2           1

stage     first iteration  end         finished
noise_pe  0                -           no

session   first iteration  started                    lisatools
0         0                2027-03-01T09:30:12+00:00  2.0.0
```

A few words are needed for the rest of this page.

- A *branch* is one type of source, or one part of the noise. The large fits have `gb` (galactic
  binaries), `vgb` (verification binaries), `mbh` (massive black hole binaries), `emri`, `sobbh`
  (stellar-mass black hole binaries), `psd` (the instrument noise) and `galfor` (the foreground of
  the unresolved binaries).
- A *walker* is one complete state of the fit: all sources and the noise. Several walkers explore
  the same posterior.
- A *leaf* is a slot for one source. Slots can be empty.
- An *iteration* is one saved state of all walkers. The first is number 0.
- A *stage* is a part of the run with its own way of sampling, for example a search and then the
  parameter estimation.
- A *session* is one start of the run. Long fits are stopped and continued many times.

`run` works like a dictionary: `run["line"]` is one branch, and `for name in run` goes through all
of them.

## 2. Get the samples

```python
table = run["line"].samples(discard=100)
print(table.head())
```

```text
   iteration  walker  leaf  log10_amp     f_mhz
0        100       0     0 -21.501979  3.999577
1        100       1     0 -21.505727  3.999975
2        100       2     0 -21.506501  3.999343
3        100       3     0 -21.498933  3.999751
4        101       0     0 -21.506253  3.999879
```

There is one row per source, walker and iteration. Empty slots are left out. `discard=100` leaves
out the first 100 iterations, and `thin=5` would then keep every fifth. `walker=0` gives one
walker only.

These are the parameters that the fit samples. Often they are not the ones you want: the noise
levels of this fit are sampled as logarithms. Ask for the physical parameters instead:

```python
print(run["psd"].parameters(), run["psd"].parameters("physical"))
noise = run["psd"].samples(discard=100, basis="physical")
print(noise[["Soms_d", "Sa_a"]].describe().loc[["mean", "std"]])
```

From here on it is a normal data frame. The mean of every walker, a credible interval and a figure:

```python
print(noise.groupby("walker")["Soms_d"].mean())
print(table["f_mhz"].quantile([0.05, 0.5, 0.95]))
table.plot.scatter("log10_amp", "f_mhz")
```

**In `gb`, a leaf is not a source.** Sources appear and disappear during the fit, so the same slot
can hold different binaries at different iterations. Follow a binary by its frequency:

```python
near = table[(table["f_mhz"] - 4.0).abs() < 0.01]
```

In all other branches of the large fits, a leaf is the same source throughout:
`table[table["leaf"] == 3]`.

### Names and units

| Branch | Sampled | Physical |
|---|---|---|
| `gb`, `vgb` | `dist` kpc, `f0` mHz, `Mc` solar masses, `fdot_astro_ratio` = fdot / fdot from gravitational waves − 1 | `A`, `f0` Hz, `fdot` Hz/s |
| `mbh` | `logM` ln of the total mass, `Q` = m1/m2, `dist` Gpc | `m1`, `m2` solar masses, `dist` Mpc |
| `emri` | `logm1` ln of the mass, `dist` Gpc | `m1`, `m2` solar masses, `dist` Gpc |
| `sobbh` | `logm1`, `logm2`, `dist` Gpc, `f_low` Hz | `m1`, `m2` solar masses, `dist` Gpc |

Angles are in radians; many are sampled as their cosine or sine, such as `cos_iota` and `sin_delta`.
`alpha` and `delta` are right ascension and declination. `vgb` keeps the known frequency and sky
position fixed, so they appear only in the physical parameters.

## 3. Has the fit settled?

```python
likelihood = run.log_like()
print(likelihood.iloc[[0, 10, 100, -1]])
likelihood.plot()
```

```text
walker                0             1             2             3
iteration                                                        
0          36170.347020  36137.363468  36776.484995  36467.517458
10         36580.319135  36788.065151  36790.043276  36787.466353
100        36789.748177  36789.884422  36787.509925  36790.187327
299        36789.339175  36790.041732  36789.688100  36786.276957
```

There is one row per iteration and one column per walker. Discard the iterations before the lines
become flat, and be suspicious of a walker that stays below the others.

The number of sources is the other thing to look at, above all for `gb`, where it changes:

```python
print(run.n_sources(discard=298))
print(run["line"].n_sources().max().max())
```

The prior can be split up by branch. Not every branch stores its part; what is left for those is in
one column together.

```python
prior = run.log_prior(by_branch=True)
print(prior["psd"].tail(2))
```

## 4. How well did it sample?

```python
print(run["psd"].acceptance(discard=100)[["in_model", "swaps"]])
print(run["psd"].temperatures())
print(run.stages())
```

`acceptance` gives the accepted fraction of the steps within the model, of the steps that add or
remove a source (`rj`), and of the swaps with the next hotter temperature. `temperatures` gives the
inverse temperatures at the last iteration. Temperature 0 is the cold chain, the samples of the
posterior; `samples(temperature=1)` returns a hotter one. A long fit may keep the hotter ones of `gb`
only for some iterations, to save space. `run["gb"].kept_iterations()` lists them.

For sources, ask for the signal-to-noise ratio: `samples(inner_products=True)` adds the columns
`d_h` and `h_h`, and the square root of `h_h` is the optimal ratio. Branches that you added
yourself do not have them.

## 5. The noise and the grid

```python
grid = run.domain_settings()
print(grid.Nf, grid.Nt, grid.data_dt)        # frequency layers, time steps, seconds per sample
covariance = run.sensitivity(iteration=-1, walker=0)
print(covariance.sens_mat.shape)             # channel, channel, frequency, time
```

`run.sensitivity` rebuilds the noise covariance of one walker from its noise parameters, with the
noise model that the file describes. For a fit with unequal arms, the file holds the light travel
times that the fit used, one set for every time step of the grid. Files from older versions do not,
until the fit is continued with a new version; the error message then says how to pass them.

## 6. The residual and a template

A store holds parameters, not data. While it runs, a fit writes the data and the residual of every
walker to a second file next to the store, `<something>_testing_residual_snapshot.npz`. If you have
that file too:

```python
residual = run.residual(walker=0)
data = run.data()
print(type(residual).__name__, residual.arr.shape)    # channel, frequency, time
```

The snapshot belongs to one iteration, usually one of the last. For any other iteration you need
the functions that make the templates, as they were given to the fit:

```python
template = run["line"].template(line, leaf=0, walker=0, iteration=200)
residual = run.residual(200, walker=0, data=data, signal_gen={"line": line})
```

Templates of real sources need the orbits of the fit. `run.orbits()` gives them if they come with
lisatools. If they were read from a file, the store only says which one: pass that file, as in
`run.orbits("orbits.h5")`, and it is compared with the fingerprint in the store.

## 7. How was it made?

The file also says how it was made: the grid, the noise model with its tables, names, units and
priors of all parameters, and for each start of the run the versions of the code, all settings and the
environment variables.

```python
print(run.record())                         # every part, with a description and its size
print(run["psd"].priors())
print(run.sessions()[["first_iteration", "started", "lisatools", "modified"]])
print(run.settings()["general"]["nwalkers"])
```

`run.record("sessions/000/versions")` returns one part. The same is printed on the command line, where
`--show` prints one part and `--share` writes a copy for others:

```bash
lisatools_store practice/small_testing.h5
lisatools_store practice/small_testing.h5 --show sessions/000/versions
lisatools_store practice/small_testing.h5 --share small_for_others.h5
```

Look at the settings before you give a file to somebody: they contain the folders and environment
variables of your computer. The copy has neither, and nothing that was read from the data files, such as
the light travel times. Its `README` lists what is missing. The samples are in it.

A fit can only be continued with the data that its file was made with. If you are sure that other data
are right, set `fit.general.on_other_data = "warn"`.

## 8. Do the walkers agree?

Two sets of walkers should describe the same sky:

```python
from lisatools.globalfit.compare import compare_walkers

found = compare_walkers(run, [0, 1], walkers_b=[2, 3])
print(found)
found.parameters[found.parameters.verdict != "same"]        # everything is a pandas table
```

or `lisatools_store practice/small_testing.h5 --compare 0,1 2,3` on the command line. For two fits:
`compare_walkers("one_testing.h5", run_b="two_testing.h5")`, or `--compare-with two_testing.h5`.

It compares the log-likelihood, the number of sources, the parameters of each source, and the noise, and
lists the sources that only one set has. By default it takes the second half of the last stage. A
difference is given in posterior widths, and counts from half a width on, if it is six times its error.

- **What it proves.** The walkers of one fit start alike and share proposals. If they agree, that says
  little; if they differ, the chains have not mixed. Two fits with different random seeds are an
  independent check of the sampling. Neither tests the waveforms or the priors.
- **"Too slow"** means that a chain has fewer than ten independent draws. Then nobody can say whether
  the sets differ: run it longer.
- **"Stuck"** means that a walker never moved in that parameter.
- **Galactic binaries** have no fixed slot. The tool links the binaries of both sets by frequency,
  frequency derivative, amplitude and sky position. A source that each set has at a slightly different
  frequency appears twice under "only one set", with the distance in `moved_to`.

## 9. Take it to another program

```python
run["line"].to_csv("line.csv", discard=100, basis="physical")
files = run.to_csv("tables", discard=100, thin=10)     # one table per branch, and the likelihoods
print(files)
```

## While the fit is running

You can open the store of a fit that is still running. The reader changes nothing and does not
make the fit wait. It reads between two saves: a call that comes in the middle of one waits until
it is over.

`run` shows the iterations that were there when you opened the file. For the newer ones:

```python
run.refresh()
print(run.iterations)
```

## When something is missing

If the file does not hold what you ask for, you get the error `NotInStore`, which says what is
missing and how to pass it. Files from older versions of lisatools have no record of the run, until
it is continued with a new version. They do not say how `vgb` and `emri` are transformed to physical
parameters, because that needs the fixed values of each source. The same is true for a branch with a
transform of your own:

```python
run = lisatools.open_store("practice/small_testing.h5", transforms={"line": None})
```

`None` means that the sampled parameters are already the physical ones. Otherwise, give the
`TransformContainer` that the fit used.

Everything else in the file is one step further away. `run.backend` is the reader that a fit itself
uses to continue, `run["psd"].backend` the one for the extra records of a branch:

```python
print(run["psd"].backend.get_value("log_like").shape)     # iteration, temperature, walker
```
