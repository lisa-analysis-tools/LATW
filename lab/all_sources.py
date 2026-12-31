"""A small fit of all kinds of sources, on synthetic data."""
from lisatools.globalfit.stock import erebor

fit = erebor.all_sources_lite(data_mode="synthetic", file_store_dir="/tmp/all_sources", make_diagnostic_plots=False)
if "emri" in fit.branches:
    fit.remove_branch("emri")
for model, state in fit.sample(iterations=1, progress=False):
    print("ALL SOURCES", list(state.branches), state.log_like[0], flush=True)
