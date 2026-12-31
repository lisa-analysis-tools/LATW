import time, sys, os, shutil, resource
import numpy as np
from lisatools.globalfit.stock import erebor
import lisatools
name, nit, amp, days, soms = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
shutil.rmtree(name, ignore_errors=True)
t = time.time()
fit = erebor.gb_no_fg_lite(file_store_dir=name, nwalkers=int(os.environ.get("NW", 4)))
fit.general.data_mode = "synthetic"
fit.general.num_iterations = nit
fit.general.make_diagnostic_plots = False
fit.gb.nleaves_max = int(os.environ.get("LEAVES", 4)); fit.gb.num_repeat_proposals = int(os.environ.get("REP", 2))
#   A, f0, fdot, fddot, phi0, iota, psi, longitude, latitude
fit.general.gb_injection_params = np.array([[amp, 7.57e-3, 1e-16, 0.0, 1.0, 0.7, 1.2, 2.0, 0.5]])
fit.general.fixed_psd_params = [soms, 3e-15]
fit.general.tobs_target = days * 86400.0
print(fit.describe())
curr = fit.build(); print("BUILD", time.time() - t)
fit.run(); print("RUN", time.time() - t)
run = lisatools.open_store(curr.general_info.main_file_path)
print(run); print(run.n_sources()["gb"]); print(run.log_like())
s = run["gb"].samples(inner_products=True); print(run["gb"].parameters()); print(s.tail(12).to_string())
p = run["gb"].samples(basis="physical"); print(p.tail(6).to_string())
print("Tobs days", curr.general_info.Tobs/86400, "RSS", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9)
