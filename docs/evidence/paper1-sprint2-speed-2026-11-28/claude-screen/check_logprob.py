import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import screenlib as S
R, audit, both, rows, budgets = S.setup()
import tempfile
with tempfile.TemporaryDirectory() as temp:
    probe = R.new_probe(audit, both, "left", Path(temp), {}, "spatial.standard")
    crit = probe.search.criterion
    worst = {}
    for h in (1.0, 3.0, 10.0, 30.0):
        for sd in (0.0, 0.1, 0.2, 0.3):
            try:
                ev = crit.curves(h, sd)._evaluator
            except ValueError:
                continue
            for name, arr in (("log_events", ev._log_events), ("log_alive", ev._log_alive), ("log_predator", ev._log_predator)):
                a = np.asarray(arr, dtype=float); f = a[np.isfinite(a)]
                worst[name] = max(worst.get(name, -np.inf), float(f.max()) if f.size else -np.inf)
            mass = np.asarray(ev._bank.category_mass)
            worst["mass_row_sum_minus_1"] = max(worst.get("mass_row_sum_minus_1", -np.inf), float(np.abs(mass.sum(axis=1) - 1).max()))
            knots = (ev._observations.cohort_start, *ev._observations.prey_times)
            worst["knots_sorted"] = bool(np.all(np.diff(knots) >= 0))
            worst["min_arrival_minus_cohort_start"] = float(np.min(ev._bank.bank_arrivals) - ev._observations.cohort_start)
            series_eta = np.full(len(ev.site_ids), -6.0)
            val = ev.evaluate(series_eta)[0]
            worst["max_ell_series_at_eta-6"] = max(worst.get("max_ell_series_at_eta-6", -np.inf), float(val.max()))
    print(worst)
