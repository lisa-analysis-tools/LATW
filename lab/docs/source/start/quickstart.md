# Quickstart

In about ten minutes you go from a noise curve, through the signal of a galactic binary, to a small
fit that measures this binary. You need Python and a little gravitational-wave physics. A laptop is
enough.

You need `lisatools` with the extras `gb`, `globalfit` and `plot`: see [Install](install.md). Paste
the blocks one after the other into a Python session or a notebook.

## 1. A noise curve

```python
import matplotlib.pyplot as plt
import numpy as np

from lisatools.sensitivity import LISASens, get_sensitivity

f = np.logspace(-4, -1, 500)                      # frequencies in Hz
curve = get_sensitivity(f, sens_fn=LISASens, model="scirdv1", return_type="char_strain")

best = np.argmin(curve)
print(f"LISA is most sensitive near {1e3 * f[best]:.0f} mHz, at a strain of {curve[best]:.1e}")
```

`LISASens` is the usual curve, averaged over the sky. `scirdv1` is the noise level of the mission
requirements. Other levels, such as `sangria`, are in `lisatools.detector`.

## 2. The signal of a galactic binary

LISA does not record h₊ and h×. It records three combinations of laser signals between its
spacecraft, the *TDI channels* X, Y and Z. The waveform classes return these three.

```python
from lisatools.detector import EqualArmlengthOrbits
from lisatools.domains import FDSettings, FDSignal
from lisatools.sources.gb import GBXYZTDIWaveform

N, DT = 256 * 256, 5.0                            # number of samples, and seconds between them
TOBS = N * DT                                     # 3.8 days
# The frequencies of the Fourier transform
GRID = FDSettings(N=N // 2 + 1, df=1 / TOBS, force_backend="cpu")

# A coarse grid of the orbits saves memory
orbits = EqualArmlengthOrbits(dt=600.0, linear_interp_setup=False, force_backend="cpu")
waveform = GBXYZTDIWaveform(orbits=orbits)


def binary(log10_amplitude, f_mhz, phase):
    parameters = [
        10**log10_amplitude,                      # strain amplitude
        f_mhz * 1e-3,                             # gravitational-wave frequency in Hz
        1e-17,                                    # its change, in Hz/s
        0.0,                                      # and the change of the change
        phase,                                    # starting phase
        0.7,                                      # inclination
        1.2,                                      # polarization angle
        2.0,                                      # ecliptic longitude
        0.5,                                      # ecliptic latitude
    ]
    return FDSignal(waveform(np.array(parameters), TOBS, DT), GRID)


TRUTH = np.array([-21.5, 5.0, 2.0])               # log10 of the amplitude, mHz, radians
signal = binary(*TRUTH)
print(signal.arr.shape)                           # (3 channels, frequencies)
```

The *signal-to-noise ratio* (SNR) says how clearly LISA sees it. We compute it between 0.1 and 25 mHz. At
the very lowest frequencies the noise model goes to zero, and a tiny part of the signal would look like
a huge SNR there.

```python
from lisatools.analysiscontainer import AnalysisContainer
from lisatools.sensitivity import XYZ2SensitivityMatrix

BAND = FDSettings(N=N // 2 + 1, df=1 / TOBS, min_freq=1e-4, max_freq=2.5e-2, force_backend="cpu")
in_band = FDSignal(signal.arr, BAND)                      # keeps the frequencies of BAND
noise = XYZ2SensitivityMatrix(BAND, model="scirdv1")      # the noise of X, Y, Z and their correlations
print(f"SNR = {AnalysisContainer(in_band, noise).snr():.0f}")
```

It prints `SNR = 31`. This binary is far louder than a typical one, so that four days of data are
enough.

An `AnalysisContainer` holds one set of data with its noise. It also gives likelihoods and inner
products. Here is what it compares, for channel X:

```python
from lisatools.sensitivity import X2TDISens

noise_x = get_sensitivity(BAND.f_arr, sens_fn=X2TDISens, model="scirdv1", return_type="ASD")
signal_x = 2 * np.abs(in_band.arr[0]) * np.sqrt(BAND.df)

plt.figure(figsize=(6, 3.5))
plt.loglog(BAND.f_arr, noise_x, color="0.5", label="noise")
plt.loglog(BAND.f_arr, np.where(signal_x > 0, signal_x, np.nan), lw=2, label="binary")
plt.ylim(1e-23, 1e-18)
plt.xlabel("frequency [Hz]")
plt.ylabel(r"channel X [1/$\sqrt{\mathrm{Hz}}$]")
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig("quickstart_binary.png", dpi=110)
```

![Channel X: the noise curve, and the binary as a narrow line at 5 mHz that rises above it](quickstart_binary.png)

Divide the binary by the noise at each frequency, square, and add up: that is the square of the SNR
in this channel.

## 3. Fit it

Real LISA data contain many thousands of signals that overlap, so they are fitted together. This is
the *global fit*. It is experimental: names and settings will change.

`erebor` is the name of the ready-made global fits in lisatools. `erebor.blank` is the empty one: a
small stretch of data and no sources. We ask for simulated noise, and add our binary to the fit and
to the data.

```python
from eryn.priors import UniformDistribution
from lisatools.globalfit.stock import erebor

fit = erebor.blank(nwalkers=4, ntemps=1, include_noise=True, min_freq=1e-3,
                   file_store_dir="quickstart_fit", make_diagnostic_plots=False)

fit.add_branch(
    "binary",
    ndim=3,
    priors={
        0: UniformDistribution(-23.0, -21.0),     # log10 of the amplitude
        1: UniformDistribution(4.99, 5.01),       # frequency in mHz
        2: UniformDistribution(0.0, 2 * np.pi),   # starting phase
    },
    signal_gen=binary,                            # the function from above
    injection=TRUTH[None, :],                     # start near these values
)
fit.build()

data = fit.general_info.input_data_residual_array
data.add_signal(binary(*TRUTH).transform(data.settings))
```

- A *branch* is one kind of source in the fit, with its parameters, priors and templates.
- A *walker* is one complete, independent state of the fit. It has parameters for every source, and
  its own *residual*: the data minus all its templates. Here there are four.

Now sample. Each round of the loop moves every walker once. This takes about 20 seconds:

```python
chain = []
for model, state in fit.sample(iterations=60, store=False, progress=False):
    chain.append(state.branches["binary"].coords[0, :, 0].copy())       # [walker, parameter]

chain = np.array(chain[10:])                      # leave out the beginning
for name, true, mean, spread in zip(["log10 amplitude", "f [mHz]", "phase"], TRUTH,
                                    chain.mean(axis=(0, 1)), chain.std(axis=(0, 1))):
    print(f"{name:16s} true {true:9.5f}   found {mean:9.5f} +- {spread:.5f}")
```

The true values should be within two or three times the spread. For
the amplitude you can check the spread by hand: it should be close to 0.43 / SNR = 0.014.

You did not choose a sampler, so the fit used its default for a new source, `SliceMove`, which needs
no settings.

## Where to go next

- **Your own source or sampler:** [Add a source](../howto/add_a_source.md) and
  [Three ways in](../howto/three_ways_in.md).
- **More sources and the response:** LATW tutorials 04 to 06, in this documentation.
- **The large fits:** LATW tutorials 01 to 03, then [Memory and scaling](../concepts/memory.md).
- **A word you do not know:** the [Glossary](../concepts/glossary.md).
- **Something failed:** [Troubleshooting](troubleshooting.md).
