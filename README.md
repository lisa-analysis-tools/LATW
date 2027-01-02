# LISA Analysis Tools Workshop (LATW)

Notebooks that teach the analysis of LISA data with the
[LISA Analysis Tools](https://github.com/lisa-analysis-tools/lisa-analysis-tools): noise and signals, the
waveforms of the sources, sampling, and a small global fit. You need Python and a little
gravitational-wave physics, and no GPU.

**Before the workshop:** follow [INSTALL.md](INSTALL.md) at home, and allow an hour for it. It downloads
about 1 GB. Then run `tutorials/00a_InstallCheck.ipynb`, which says within a minute whether everything
works.

This is the `dev` branch, for the development versions of the packages. The
[`main` branch](https://github.com/lisa-analysis-tools/LATW/tree/main) is for the versions on PyPI
(`pip install lisaanalysistools ...`).

## In which order

If all of this is new to you: `00a`, `04`, `07`, `01`, `09`, `11`, and the exercises `X1`, `X3` and `X6` in
between. `05` and `06` are about the sources. `02`, `03` and `08` are for people who build a fit of their
own or change the code. Every notebook says at the top how long it takes and how much memory it needs.

## The tutorials

**Informational track** (`tutorials/`) — instructive, fully executed;
each section opens with a TL;DR and one minimal cell. The parts called
"Going deeper" can wait:

- `00a` Install check: is everything there, and does a tiny global fit run?
- `00` Setup & Atlas — the packages, what lives where, and how to find it.
- `01` A first global fit — find a galactic binary in simulated data, look at
  what comes out, and change the data.
- `02` Stock global fits in depth — data processors, settings, recipes,
  and writing your own Move-level module.
- `03` Stock global fit gallery — a deep demo of every stock fit.
- `04` Foundations — domains (TD/FD/STFT/WDM), sensitivity, the detector,
  and `AnalysisContainer` (from one SNR to the global fit's residuals).
- `05` Response & TDI — from a waveform to a LISA data stream.
- `06` Source waveforms — GB, MBHB, EMRI, SOBHB with the stock classes
  (exactly the way the global fit builds them).
- `07` Sampling with Eryn — from a toy MCMC to the global fit's engine.
- `08` Backends & the dev workflow — Python/C++/CUDA/JAX, install.sh,
  and how to develop for the stack.
- `09` Reading the output of a global fit — has it settled, do the walkers
  agree, what are the parameters, does the residual look like noise? With
  `lisatools.open_store`, on a small synthetic fit.
- `10` Joint light-curve and gravitational-wave fit of one binary (contributed
  by Michael Coughlin; it runs with a small eclipse model, or with `lcurve_rs`)
- `11` Blocks that take turns — write a galactic binary and the noise as two
  small classes and fit them together, in a test fit with one walker. Why one
  walker is not enough for a result, how a block written for
  [enchilada](https://github.com/nsgs-analysis-center/enchilada) runs here, and
  the same blocks in a fit with four walkers.

**Exercise track** (`tutorials/further/`) — the workshop series proper
(Tasks + Questions; answers in `further/answers/`). Baseline: if you want
to do a real research project on LISA data analysis, you should generally
understand and be able to work through these tutorials.

- `X1` Sensitivity, SNR, inner products & likelihoods
- `X2` EMRIs + response/TDI (ends with a standalone EMRI MCMC; needs a file of
  5.1 GB, and `X6` first)
- `X3` Fixed-dimensional MCMC with Eryn
- `X4` MBHBs & MCMC (with heterodyned/fast likelihoods)
- `X5` RJMCMC with Eryn
- `X6` Galactic binaries: MCMC & RJ (with the fast GB likelihood)
- `X7` Stellar-origin BHBs
- `X8` A mini global fit (build, swap parts, write your own module)

Contributor conventions (cell skeleton, answer markers, runtime/memory
budgets): [tutorials/STYLE.md](tutorials/STYLE.md). Execute everything via
`scripts/run_all.sh` (sequential, thread-pinned).

## Code of Conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), based on the LISA Consortium
code of conduct.

## Authors

* **Michael Katz**

## Contributors / Organizing Committee

* Nikos Karnesis
* Natalia Korsakova
* Argyro Sasli
* Albin Nilsson
* Rodrigo Tenorio
* Durgesh Rai
* Christian Chapman-Bird
