# Glossary

Words that these pages use, and that mean something special here.

| Word | Meaning |
|---|---|
| backend | the compiled code that does the computation: `cpu`, or `cuda12x` and `cuda13x` for an NVIDIA GPU |
| branch | one kind of source in a global fit, with its parameters, priors and templates. The noise is a branch too |
| container | an `AnalysisContainer`: data, or a residual, together with its noise. It gives SNRs and likelihoods |
| erebor | the name of the ready-made global fits that come with lisatools: `lisatools.globalfit.stock.erebor` |
| extra | an optional part of a Python package, written in square brackets: `lisaanalysistools[gb]` |
| F-statistic | a detection statistic for galactic binaries. lisatools uses it to propose new ones |
| global fit | one fit of all signals and the noise together. LISA needs it because its signals overlap |
| heterodyne | a fast way to compute a likelihood: compare with a reference template that is close, so that only slow differences remain |
| information matrix | how sharply the likelihood falls off around a point. It gives good step sizes |
| `lite` | at the end of a name: a stock fit made small enough for a laptop, to try things out |
| LATW | the LISA Analysis Tools Workshop: the tutorials |
| leaf | one source of a branch. A fit with 5000 galactic binaries has 5000 leaves in the branch `gb` |
| mojito | a set of simulated LISA data. lisatools reads its files with the extra `mojito` |
| move | one update of the state: propose new values, then accept or reject them |
| residual | the data minus the templates of all sources |
| reversible jump (RJ) | steps that add or remove a source, so that the number of sources is measured too |
| stage | a part of a run with its own list of moves, for example a search and then the measurement |
| state | the present parameters of all walkers, with their likelihoods |
| stock fit | a ready-made configuration. You change its settings instead of writing your own |
| store | the HDF5 file into which a run writes its samples |
| TDI | time-delay interferometry: the combination of laser signals that removes the laser noise. Its channels are X, Y, Z, or A, E, T |
| temperature | a copy of the fit with a flattened likelihood, which explores more freely. A ladder of them helps the cold one, which is the real posterior |
| walker | one complete, independent state of the fit, with parameters for every source and its own residual |
| WDM | a wavelet transform, named after Wilson, Daubechies and Meyer. It shows a signal in time and frequency at once. The global fits work in it |

The abbreviations for the sources: `gb` galactic binaries, `vgb` verification binaries (known from
telescopes), `mbh` massive black hole binaries, `sobbh` stellar-mass black hole binaries, `emri`
extreme mass-ratio inspirals, `galfor` the foreground of the unresolved galactic binaries, `psd` the
instrument noise.
