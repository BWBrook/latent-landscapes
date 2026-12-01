"""Development instrumentation for decision-preserving trial screening (Claude, 1 Dec 2026).

Not part of any candidate. Mirrors 4537394's raw-site value computation and adds a
certified per-site upper bound on the site log likelihood.
"""

import argparse
import inspect
import json
import math
import os
import sys
import tempfile
import textwrap
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
REPLAY = ROOT / "artifacts/sprint2/speed-20261128/replay"
JOURNAL = ROOT / (
    "artifacts/sprint2/rehearsal-20261128/returned/results/"
    "anchors-q-base-corridor-0-increased_heterogeneity-mu0.001-h1-C-dense_lean/checkpoints"
)
FITS = ROOT / (
    "artifacts/sprint2/boundary-resume-20261121/raw/fit-results/"
    "repair-fit-q-base-corridor-0-increased_heterogeneity-mu0.001-h1-C"
)


def setup():
    sys.path.insert(0, str(REPLAY))
    os.chdir(ROOT)
    import replay as R
    from make_plan import X

    ns = argparse.Namespace(
        candidate=(REPLAY / "X").resolve(), candidate_sha=X, role="X", audit=REPLAY / "frozen_pair.py"
    )
    audit = R.candidate_audit(ns)
    identity = json.loads((JOURNAL / "identity.json").read_bytes())["identity"]
    override = json.loads((REPLAY / "local-inputs.json").read_bytes())
    paths = {
        "left": Path(str(FITS) + "-dense/attempt-0002/fit/receipt.json"),
        "right": Path(str(FITS) + "-lean/attempt-0002/fit/receipt.json"),
    }
    both = {s: R.evidence(audit, identity, s, override, paths[s]) for s in ("left", "right")}
    rows, budgets = R.traversal(audit, both, JOURNAL, identity)
    R.validated_data(audit, both, override)
    return R, audit, both, rows, budgets


def modules():
    from latent_landscapes import arc2b_campaign as arc2b
    from latent_landscapes import differentiable_likelihood as DL
    from latent_landscapes import preinvasion_likelihood as likelihood

    return arc2b, DL, likelihood


def _lse(log_terms):
    if not len(log_terms):
        raise FloatingPointError("positive mixture has no components")
    maximum = float(np.max(log_terms))
    weights = np.exp(log_terms - maximum)
    total = float(np.sum(weights))
    return maximum + math.log(total)


def raw_site_value(ev, site, eta):
    """Value-only mirror of DifferentiableSiteLikelihood._evaluate_raw_site (same operation order)."""
    arc2b, DL, likelihood = modules()
    arrivals = np.concatenate(
        (ev._bank.bank_arrivals[:, site], np.asarray(arc2b.PSEUDO_ARRIVALS, dtype=np.float64))
    )
    categories = np.searchsorted(np.asarray(likelihood.DEFAULT_PREDATOR_TIMES), arrivals, side="left")
    predator = ev._log_predator[site, categories]
    lam = math.exp(eta)
    knots = np.asarray((ev._observations.cohort_start, *ev._observations.prey_times), dtype=np.float64)
    exposure = (
        knots[:, None]
        - ev._observations.cohort_start
        + (ev.effect - 1.0) * np.maximum(knots[:, None] - arrivals[None, :], 0.0)
    )
    groups = []
    for occasion in range(len(ev._observations.prey_times)):
        event = float(ev._log_events[site, occasion])
        delta = exposure[occasion + 1] - exposure[occasion]
        valid = np.isfinite(predator) & (delta > 0.0)
        if not math.isfinite(event) or not np.any(valid):
            continue
        left = exposure[occasion, valid]
        z = lam * delta[valid]
        loss0 = DL._log_loss_values(z)
        log_terms = event + predator[valid] - lam * left + loss0
        groups.append(_lse(log_terms))
    alive = float(ev._log_alive[site])
    valid = np.isfinite(predator)
    if math.isfinite(alive) and np.any(valid):
        terminal = exposure[-1, valid]
        groups.append(_lse(alive + predator[valid] - lam * terminal))
    if not groups:
        raise FloatingPointError("zero observed-history probability")
    return _lse(np.asarray(groups, dtype=np.float64)) - math.log(
        ev._bank.bank_size + arc2b.CATEGORY_COUNT
    )


_BANK_CACHE = {}


def bound_data(ev):
    """Per-evaluator constants for the certified upper bound (cached on the evaluator)."""
    data = getattr(ev, "_claude_bound", None)
    if data is not None:
        return data
    arc2b, DL, likelihood = modules()
    bank = ev._bank
    key = (bank.bank_arrivals.__array_interface__["data"][0], bank.bank_arrivals.shape)
    log_mass = _BANK_CACHE.get(key)
    if log_mass is None:
        times = np.asarray(likelihood.DEFAULT_PREDATOR_TIMES)
        cats = np.searchsorted(times, bank.bank_arrivals, side="left")
        sites = cats.shape[1]
        counts = np.zeros((sites, arc2b.CATEGORY_COUNT), dtype=np.float64)
        for c in range(arc2b.CATEGORY_COUNT):
            counts[:, c] = np.sum(cats == c, axis=0)
        pseudo = np.searchsorted(times, np.asarray(arc2b.PSEUDO_ARRIVALS), side="left")
        np.add.at(counts, (slice(None), pseudo), 1.0)
        with np.errstate(divide="ignore"):
            log_mass = np.log(counts / (bank.bank_size + arc2b.CATEGORY_COUNT))
        _BANK_CACHE[key] = (log_mass, cats.shape[0])
        log_mass = _BANK_CACHE[key]
    log_mass = log_mass[0]
    obs = ev._observations
    knots = np.asarray((obs.cohort_start, *obs.prey_times), dtype=np.float64)
    tau0 = float(obs.cohort_start)
    h = float(ev.effect)
    upper = np.array([10.0 * (c + 1) for c in range(arc2b.CATEGORY_COUNT - 1)] + [math.inf])
    with np.errstate(invalid="ignore"):
        late = np.where(np.isinf(upper)[None, :], 0.0, np.maximum(knots[:, None] - upper[None, :], 0.0))
    emin = (knots[:, None] - tau0) + (h - 1.0) * late  # (K+1) x C
    delta = np.diff(knots)  # K
    base = log_mass + ev._log_predator  # S x C
    events = np.array(ev._log_events, dtype=np.float64)  # S x K
    events[:, delta <= 0.0] = -math.inf
    data = dict(base=base, events=events, alive=np.asarray(ev._log_alive, dtype=np.float64),
                emin=emin, delta=np.where(delta > 0.0, delta, 0.0), h=h)
    ev._claude_bound = data
    return data


def site_upper_bounds(ev, lam):
    """U_i >= log L_i for every site, valid for finite positive hazards lam."""
    d = bound_data(ev)
    K = d["delta"].shape[0]
    emin_occ = d["emin"][:K, :].T  # C x K
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        z = lam[:, None] * d["h"] * d["delta"][None, :]  # S x K
        loss = np.where(z > 0.0, np.log(-np.expm1(-z)), -math.inf)
        occ = (
            d["base"][:, :, None]
            + d["events"][:, None, :]
            - lam[:, None, None] * emin_occ[None, :, :]
            + loss[:, None, :]
        )
        alive = d["base"] + d["alive"][:, None] - lam[:, None] * d["emin"][K, :][None, :]
        terms = np.concatenate((occ.reshape(occ.shape[0], -1), alive), axis=1)
        m = np.max(terms, axis=1)
        safe = np.where(np.isfinite(m), m, 0.0)
        out = safe + np.log(np.sum(np.exp(terms - safe[:, None]), axis=1))
        out = np.where(np.isfinite(m), out, m)
    return out


def series_mask(ev, lam):
    x = 10.0 * lam * (ev.effect - 1.0)
    if not ev._series_available:
        return np.zeros(lam.shape, dtype=bool), x
    if ev.effect == 1.0:
        return np.ones(lam.shape, dtype=bool), x
    return np.asarray(x <= ev._certified_max_x, dtype=bool), x


class Recorder:
    def __init__(self, sample_every=0):
        self.trials = []
        self.sample_every = sample_every
        self.samples = []
        self.raw_calls = 0
        self.raw_seconds = 0.0
        self.screen_seconds = 0.0
        self.sample_seconds = 0.0
        self.cur = None
        self.bound_violations = []
        self.min_slack_exact = math.inf
        self.min_slack_series = math.inf

    def trial_start(self, curves, eta0, candidate, precision, value, predicted, damping, pd, invalid):
        started = time.perf_counter()
        ev = getattr(curves, "_evaluator", None)
        rec = dict(value=float(value), predicted=float(predicted), damping=float(damping), pd=bool(pd))
        with np.errstate(all="ignore"):
            eta = eta0 + candidate
            lam = np.exp(eta)
        finite = bool(np.all(np.isfinite(candidate)) and np.all(np.isfinite(lam)) and np.all(lam > 0))
        rec["finite"] = finite
        self._U = None
        if ev is not None and finite:
            U = site_upper_bounds(ev, lam)
            series, x = series_mask(ev, lam)
            q = float(candidate @ precision @ candidate)
            rec.update(
                q=q,
                sumU=float(np.sum(U)),
                sumU_exact=float(np.sum(U[~series])),
                sumU_series=float(np.sum(U[series])),
                n_exact=int(np.sum(~series)),
                max_x=float(np.max(x)),
            )
            self._U, self._series = U, series
        self.cur = rec
        self._inv0 = invalid
        self._exact_t = 0.0
        self._exact_n = 0
        self._sample_t = 0.0
        self.screen_seconds += time.perf_counter() - started
        self._t0 = time.perf_counter()

    def trial_end(self, ratio, invalid, c_ell):
        elapsed = time.perf_counter() - self._t0
        rec = self.cur
        failed = invalid != self._inv0
        rec.update(
            ratio=float(ratio),
            accepted=bool(ratio > 1e-4),
            invalid=bool(failed),
            t_eval=elapsed - self._sample_t,
            t_exact=self._exact_t,
            n_exact_evaluated=self._exact_n,
        )
        if not failed and c_ell is not None and self._U is not None:
            c_ell = np.asarray(c_ell)
            series = self._series
            rec["sum_ell_series"] = float(np.sum(c_ell[series]))
            rec["sum_ell_exact"] = float(np.sum(c_ell[~series]))
            rec["sum_ell"] = float(np.sum(c_ell))
            slack = self._U - c_ell
            rel = slack / np.maximum(1.0, np.abs(c_ell))
            self.min_rel_slack = min(getattr(self, "min_rel_slack", np.inf), float(np.min(rel)))
            worst = int(np.argmin(rel))
            if float(rel[worst]) < getattr(self, "worst_rel", (np.inf,))[0]:
                self.worst_rel = (float(rel[worst]), float(slack[worst]), float(self._U[worst]), float(c_ell[worst]), bool(series[worst]))
            if np.any(~series):
                self.min_slack_exact = min(self.min_slack_exact, float(np.min(slack[~series])))
            if np.any(series):
                self.min_slack_series = min(self.min_slack_series, float(np.min(slack[series])))
            if np.any(slack < 0.0):
                bad = np.flatnonzero(slack < 0.0)
                self.bound_violations.append(
                    dict(sites=bad[:5].tolist(), slack=slack[bad[:5]].tolist(),
                         series=series[bad[:5]].tolist())
                )
        self.trials.append(rec)
        self.cur = None

    def report(self):
        return dict(
            trials=self.trials,
            raw_calls=self.raw_calls,
            raw_seconds=self.raw_seconds,
            screen_seconds=self.screen_seconds,
            sample_seconds=self.sample_seconds,
            samples=self.samples,
            bound_violations=self.bound_violations,
            min_slack_exact=self.min_slack_exact,
            min_slack_series=self.min_slack_series,
            min_rel_slack=getattr(self, "min_rel_slack", None),
            worst_rel=getattr(self, "worst_rel", None),
        )


def instrument(rec):
    """Install hooks on the frozen _mode_branch and raw evaluator; return an uninstall function."""
    from latent_landscapes.differentiable_likelihood import DifferentiableSiteLikelihood
    from latent_landscapes.spatial_profile import SpatialProfileCriterion

    mode = SpatialProfileCriterion._mode_branch
    source = textwrap.dedent(inspect.getsource(mode))

    def insert(needle, prefix):
        nonlocal source
        if source.count(needle) != 1:
            raise RuntimeError(f"instrumentation site changed: {needle}")
        indent = needle[: len(needle) - len(needle.lstrip())]
        source = source.replace(needle, indent + prefix + "\n" + needle)

    insert(
        "        if np.all(candidate > lower) and np.all(candidate < upper):",
        "recorder.trial_start(curves, eta0, candidate, precision, value, predicted, damping, "
        "positive_definite, invalid_trials)",
    )
    insert(
        "        if ratio > 1e-4:",
        "recorder.trial_end(ratio, invalid_trials, locals().get('c_ell'))",
    )
    env = dict(mode.__globals__, recorder=rec)
    exec(compile(source, inspect.getsourcefile(mode), "exec"), env)

    raw = DifferentiableSiteLikelihood._evaluate_raw_site

    def timed(self, site, eta):
        started = time.perf_counter()
        try:
            out = raw(self, site, eta)
        finally:
            dt = time.perf_counter() - started
            rec.raw_calls += 1
            rec.raw_seconds += dt
            if rec.cur is not None:
                rec._exact_t += dt
                rec._exact_n += 1
        if rec.sample_every and rec.raw_calls % rec.sample_every == 0:
            s0 = time.perf_counter()
            order = (rec.raw_calls // rec.sample_every) % 2
            if order:
                a = time.perf_counter(); v = raw_site_value(self, site, eta); tv = time.perf_counter() - a
                a = time.perf_counter(); full = raw(self, site, eta); tf = time.perf_counter() - a
            else:
                a = time.perf_counter(); full = raw(self, site, eta); tf = time.perf_counter() - a
                a = time.perf_counter(); v = raw_site_value(self, site, eta); tv = time.perf_counter() - a
            same = (v == out[0]) or (math.isnan(v) and math.isnan(out[0]))
            rec.samples.append([tf, tv, bool(same), float(out[0]), float(v), order])
            spent = time.perf_counter() - s0
            rec.sample_seconds += spent
            if rec.cur is not None:
                rec._sample_t += spent
        return out

    DifferentiableSiteLikelihood._evaluate_raw_site = timed
    SpatialProfileCriterion._mode_branch = env["_mode_branch"]

    def uninstall():
        SpatialProfileCriterion._mode_branch = mode
        DifferentiableSiteLikelihood._evaluate_raw_site = raw

    return uninstall
