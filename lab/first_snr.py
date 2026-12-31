"""The SNR of a galactic binary on a grid from f = 0, as in the first version of the Quickstart."""
import numpy as np
from lisatools.analysiscontainer import AnalysisContainer
from lisatools.detector import EqualArmlengthOrbits
from lisatools.domains import FDSettings, FDSignal
from lisatools.sensitivity import XYZ2SensitivityMatrix
from lisatools.sources.gb import GBXYZTDIWaveform

N, DT = 256 * 256, 5.0
TOBS = N * DT
orbits = EqualArmlengthOrbits(dt=600.0, linear_interp_setup=False, force_backend="cpu")
waveform = GBXYZTDIWaveform(orbits=orbits)
for f0 in (5e-3, 2.5e-2, 3.5e-2):
    parameters = np.array([10**-21.5, f0, 1e-17, 0.0, 2.0, 0.7, 1.2, 2.0, 0.5])
    for band in ({}, dict(min_freq=1e-4), dict(min_freq=1e-4, max_freq=2.9e-2)):
        grid = FDSettings(N=N // 2 + 1, df=1 / TOBS, force_backend="cpu")
        signal = FDSignal(waveform(parameters, TOBS, DT), grid)
        cut = FDSettings(N=N // 2 + 1, df=1 / TOBS, force_backend="cpu", **band)
        snr = AnalysisContainer(signal.transform(cut), XYZ2SensitivityMatrix(cut, model="scirdv1")).snr()
        print("FIRST SNR", f0, band, round(float(snr), 2), flush=True)
