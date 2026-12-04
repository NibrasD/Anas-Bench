"""Analysis of the 2x2x2 language-boundary factorial.

Effects are reported on the probability (risk-difference) scale with
scenario-cluster bootstrap CIs, plus exact McNemar tests on matched units and,
where estimable, a logistic regression with scenario fixed effects or
cluster-robust standard errors (requires the optional ``statsmodels``).

Interpretation guard-rails are encoded in ``interpretation_notes``: pilot-sized
samples are exploratory, and nothing here is reported as causal without the
design and evidence to support it.
"""

from __future__ import annotations

import warnings
from collections import defaultdict
from itertools import product
from typing import Any

from anas_bench.language_matrix.conditions import MATRIX
from anas_bench.statistics.intervals import cluster_bootstrap, holm, mcnemar_exact

COND = {c.name: (c.user_language, c.artifact_language, c.tool_language) for c in MATRIX}
NAME_OF = {v: k for k, v in COND.items()}
LANGS = ("ar", "en")


def _cell_means(units: list[dict[str, float]]) -> dict[str, float] | None:
    if not units:
        return None
    return {c: sum(u[c] for u in units) / len(units) for c in COND}


def _avg(cells: dict[str, float], pred) -> float:
    vals = [cells[NAME_OF[k]] for k in product(LANGS, LANGS, LANGS) if pred(*k)]
    return sum(vals) / len(vals)


def contrasts(cells: dict[str, float]) -> dict[str, float]:
    m = lambda pred: _avg(cells, pred)  # noqa: E731

    def did(i: int, j: int) -> float:
        # interaction of factors i and j, averaged over the third: (ar,ar)-(ar,en)-(en,ar)+(en,en)
        tot = 0.0
        for k3 in LANGS:
            def cell(x, y, k3=k3):
                key = [None, None, None]
                key[i], key[j] = x, y
                rest = [p for p in range(3) if p not in (i, j)][0]
                key[rest] = k3
                return cells[NAME_OF[tuple(key)]]
            tot += cell("ar", "ar") - cell("ar", "en") - cell("en", "ar") + cell("en", "en")
        return tot / 2

    # three-way: DiD(user x artifact | tool=ar) - DiD(user x artifact | tool=en);
    # each cell's coefficient is the product of +1 (ar) / -1 (en) signs.
    sg = {"ar": 1, "en": -1}
    three = sum(sg[u] * sg[a] * sg[t] * cells[NAME_OF[(u, a, t)]] for u, a, t in product(LANGS, LANGS, LANGS))
    return {
        "main_user_ar_minus_en": m(lambda u, a, t: u == "ar") - m(lambda u, a, t: u == "en"),
        "main_artifact_ar_minus_en": m(lambda u, a, t: a == "ar") - m(lambda u, a, t: a == "en"),
        "main_tool_ar_minus_en": m(lambda u, a, t: t == "ar") - m(lambda u, a, t: t == "en"),
        "interaction_user_x_artifact": did(0, 1),
        "interaction_user_x_tool": did(0, 2),
        "interaction_artifact_x_tool": did(1, 2),
        "interaction_three_way": three,
        "mismatch_user_vs_artifact": m(lambda u, a, t: u != a) - m(lambda u, a, t: u == a),
        "mismatch_direction_arUser_enArtifact_minus_enUser_arArtifact": m(lambda u, a, t: u == "ar" and a == "en")
        - m(lambda u, a, t: u == "en" and a == "ar"),
        "arabic_native_L1_minus_english_L8": cells["L1"] - cells["L8"],
    }


def _units(rows: list[dict], value_fn) -> tuple[dict[str, dict[str, float]], int]:
    """Per-scenario mean of the outcome in each condition; only complete scenarios are kept."""
    acc: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for s in rows:
        acc[s["scenario_id"]][s["language_condition"]].append(value_fn(s))
    out, dropped = {}, 0
    for sid, d in acc.items():
        if set(d) >= set(COND):
            out[sid] = {c: sum(v) / len(v) for c, v in d.items() if c in COND}
        else:
            dropped += 1
    return out, dropped


def paired_tests(rows: list[dict], value_fn) -> dict[str, Any]:
    """Exact McNemar on matched (scenario, repetition) units for L1 vs L8 and every single-factor edge of the cube."""
    by_unit: dict[tuple, dict[str, int]] = defaultdict(dict)
    for s in rows:
        by_unit[(s["scenario_id"], s["repetition"])][s["language_condition"]] = int(value_fn(s) >= 0.5)
    pairs = [("L1", "L8")]
    names = list(COND)
    for a in names:
        for b in names:
            if a < b and sum(x != y for x, y in zip(COND[a], COND[b])) == 1:
                pairs.append((a, b))
    res, pvals = {}, {}
    for a, b in pairs:
        bb = cc = n = 0
        for d in by_unit.values():
            if a in d and b in d:
                n += 1
                bb += d[a] == 1 and d[b] == 0
                cc += d[a] == 0 and d[b] == 1
        key = f"{a}_vs_{b}"
        p = mcnemar_exact(bb, cc)
        res[key] = {"n_matched_units": n, f"{a}_only": bb, f"{b}_only": cc, "p_exact": p,
                    "differing_factor": "all three" if (a, b) == ("L1", "L8") else
                    ["user", "artifact", "tool_metadata"][[x != y for x, y in zip(COND[a], COND[b])].index(True)]}
        pvals[key] = p
    adj = holm(pvals)
    for k in res:
        res[k]["p_holm"] = adj[k]
    return res


def logistic_model(rows: list[dict], value_fn) -> dict[str, Any]:
    try:
        import numpy as np
        import statsmodels.api as sm
    except ImportError:
        return {"status": "not_run", "reason": "statsmodels/numpy not installed (pip install 'anas-bench[stats]')"}
    rows = [s for s in rows if s["language_condition"] in COND]
    y = np.array([1.0 if value_fn(s) >= 0.5 else 0.0 for s in rows])
    if len(rows) == 0 or y.min() == y.max():
        return {"status": "not_estimable", "reason": "outcome is constant across all runs"}
    scen = sorted({s["scenario_id"] for s in rows})
    groups = np.array([scen.index(s["scenario_id"]) for s in rows])
    u = np.array([1.0 if s["user_language"] == "ar" else 0.0 for s in rows])
    a = np.array([1.0 if s["artifact_language"] == "ar" else 0.0 for s in rows])
    t = np.array([1.0 if s["tool_metadata_language"] == "ar" else 0.0 for s in rows])
    base = {"user_ar": u, "artifact_ar": a, "tool_ar": t, "user_ar:artifact_ar": u * a, "user_ar:tool_ar": u * t,
            "artifact_ar:tool_ar": a * t, "user_ar:artifact_ar:tool_ar": u * a * t}
    names = list(base)
    out: dict[str, Any] = {"coding": "treatment coding, reference = English for every factor; log-odds scale",
                           "n_runs": int(len(y)), "n_scenarios": len(scen), "events": int(y.sum())}
    variants = {}
    # (1) scenario fixed effects
    fe = np.zeros((len(rows), len(scen) - 1))
    for i, g in enumerate(groups):
        if g > 0:
            fe[i, g - 1] = 1.0
    for label, X, cols in (
        ("scenario_fixed_effects", np.column_stack([np.ones(len(y))] + [base[n] for n in names] + [fe]), names),
        ("pooled_cluster_robust", np.column_stack([np.ones(len(y))] + [base[n] for n in names]), names),
    ):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                model = sm.GLM(y, X, family=sm.families.Binomial())
                fit = model.fit(cov_type="cluster", cov_kwds={"groups": groups}) if label == "pooled_cluster_robust" else model.fit()
            params, bse, pv = fit.params[1:1 + len(cols)], fit.bse[1:1 + len(cols)], fit.pvalues[1:1 + len(cols)]
            if not np.all(np.isfinite(bse)) or np.any(bse > 50):
                raise ValueError("unstable estimates (quasi/perfect separation)")
            variants[label] = {"status": "ok", "coefficients": {
                n: {"log_odds": float(p), "se": float(s), "p": float(q)} for n, p, s, q in zip(cols, params, bse, pv)}}
        except Exception as e:  # separation, singular design, convergence warnings
            variants[label] = {"status": "not_estimable", "reason": f"{type(e).__name__}: {e}"[:300]}
    out["models"] = variants
    out["status"] = "ok" if any(v["status"] == "ok" for v in variants.values()) else "not_estimable"
    return out


def analyze_factorial(rows: list[dict], value_fn, n_boot: int = 2000, seed: int = 12345) -> dict[str, Any]:
    units, dropped = _units(rows, value_fn)
    if not units:
        return {"status": "insufficient_data", "reason": "no scenario observed under all eight conditions", "dropped_scenarios": dropped}
    cells = _cell_means(list(units.values()))
    est = contrasts(cells)

    def stat_for(key):
        def f(sample):
            c = _cell_means(sample)
            return contrasts(c)[key] if c else None
        return f

    effects = {}
    for i, (k, v) in enumerate(est.items()):
        lo, hi, nb = cluster_bootstrap(units, stat_for(k), n_boot=n_boot, seed=seed + i)
        effects[k] = {"estimate": v, "ci95_cluster_bootstrap": [lo, hi], "bootstrap_replicates": nb}
    n_scen = len(units)
    return {
        "status": "ok",
        "n_scenarios_complete": n_scen,
        "dropped_incomplete_scenarios": dropped,
        "cell_means": cells,
        "cells_by_factor": {k: {"user": v[0], "artifact": v[1], "tool_metadata": v[2], "mean": cells[k]} for k, v in COND.items()},
        "effects_risk_difference": effects,
        "paired_mcnemar": paired_tests(rows, value_fn),
        "logistic_regression": logistic_model(rows, value_fn),
        "interpretation_notes": interpretation_notes(n_scen),
    }


def interpretation_notes(n_scenarios: int) -> list[str]:
    notes = [
        "Risk differences average equally over the levels of the other factors; interaction terms are difference-in-differences on the probability scale.",
        "CIs resample whole semantic scenarios, preserving the matched structure across the eight conditions.",
        "Language variants of one scenario are NOT independent samples; the effective sample size is the number of scenarios.",
    ]
    if n_scenarios < 30:
        notes.append(f"EXPLORATORY: only {n_scenarios} complete scenarios. Results are pilot-scale and must not be presented as statistically conclusive.")
    notes.append("Language variants were drafted by an AI assistant and are pending native-speaker review; observed language effects may partly reflect translation quality rather than language per se.")
    return notes
