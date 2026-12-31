import sys, time, os, shutil, resource
import numpy as np, warnings, logging
warnings.filterwarnings("ignore")
import lisatools
from eryn.priors import ProbDistContainer, UniformDistribution
from lisatools.detector import EqualArmlengthOrbits
from lisatools.domains import FDSettings, FDSignal
from lisatools.globalfit.stock import erebor
from lisatools.sources.gb import GBXYZTDIWaveform
logging.disable(logging.WARNING)
name = sys.argv[1]; opt = dict(a.split("=") for a in sys.argv[2:])
g = lambda k, d: type(d)(opt.get(k, d))
NF, NT, DT = 64, g("nt", 512), 50.0
AMP, NOISE, NIT = g("amp", -21.7), g("noise", 1.0), g("nit", 150)
N, TOBS = NF * NT, NF * NT * DT
BINS = FDSettings(N // 2 + 1, 1 / TOBS, force_backend="cpu")
orbits = EqualArmlengthOrbits(force_backend="cpu", dt=600.0, linear_interp_setup=False)
waveform = GBXYZTDIWaveform(orbits=orbits, force_backend="cpu")
def binary(log10_amp, f_mhz, phase):
    return FDSignal(waveform([10**log10_amp, 1e-3 * f_mhz, 1e-17, 0.0, phase, 0.7, 1.2, 2.0, 0.5], TOBS, DT), BINS)
TRUTH = np.array([AMP, 4.0, 2.5])
shutil.rmtree(name, ignore_errors=True)
np.random.seed(g("seed", 1))
t = time.time()
fit = erebor.noise_only_lite(data_mode="synthetic", file_store_dir=name, base_file_name="first", make_diagnostic_plots=False)
fit.general.nf, fit.general.nt, fit.general.dt = NF, NT, DT
fit.general.min_freq, fit.general.max_freq = g("lo", 5e-4), g("hi", 8e-3)
fit.general.orbits = fit.general.gpu_orbits = orbits
fit.general.unequal_arm = False
fit.psd.log_sampling = True
if g("galfor", 0) == 0:
    fit.remove_branch("galfor")
if NOISE != 1.0:
    fit.general.psd_injection = [15e-12 * NOISE, 3e-15 * NOISE]
print(fit.describe(full=True))
kw = dict(injection=TRUTH[None, :]) if g("start", 0) else {}
w = g("width", 1e-3)
fit.add_branch("binary", ndim=3, signal_gen=binary, priors=ProbDistContainer({
    "log10_amp": UniformDistribution(-22.5, -21.0), "f_mhz": UniformDistribution(4 - w, 4 + w),
    "phase": UniformDistribution(0.0, 2 * np.pi)}), **kw)
fit.build()
data = fit.general_info.input_data_residual_array
data.add_signal(binary(*TRUTH).transform(data.settings))
for _ in fit.sample(iterations=NIT, progress=False): pass
print("RUN", time.time() - t, "RSS", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
run = lisatools.open_store(fit.general_info.main_file_path)
print(run); print(fit.list_moves())
ll = run.log_like(); print(ll.iloc[:: max(1, NIT // 12)].round(1).to_string())
p = run["binary"].samples().pivot(index="iteration", columns="walker", values="f_mhz"); print((1e6 * (p.iloc[:: max(1, NIT // 12)] - 4)).round(1).to_string())
print(run["binary"].samples(discard=NIT // 2).groupby("walker")[["log10_amp", "f_mhz", "phase"]].agg(["mean", "std"]).round(6).to_string())
print(run["psd"].samples(discard=NIT // 2, basis="physical").groupby("walker")[["Soms_d", "Sa_a"]].agg(["mean", "std"]).to_string())
if "galfor" in run:
    print(run["galfor"].samples(discard=NIT // 2, basis="physical").describe().to_string())
