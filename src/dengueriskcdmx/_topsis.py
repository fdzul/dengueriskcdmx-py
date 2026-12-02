"""TOPSIS ranking (descriptive tool, not a selection criterion)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def _closeness(M, w, benefit):
    norm = np.sqrt((M**2).sum(axis=0))
    norm[norm == 0] = 1.0
    V = M / norm * w
    ideal = np.where(benefit, V.max(axis=0), V.min(axis=0))
    anti = np.where(benefit, V.min(axis=0), V.max(axis=0))
    dp = np.sqrt(((V - ideal) ** 2).sum(axis=1))
    dm = np.sqrt(((V - anti) ** 2).sum(axis=1))
    den = dp + dm
    return np.where(den == 0, 0.5, dm / np.where(den == 0, 1, den))


def topsis_rank(data, criteria, benefit, weights=None, id=None, n_sim=0, seed=1):
    """Rank alternatives with TOPSIS.

    Parameters
    ----------
    data : pandas.DataFrame
    criteria : list of str
        Numeric columns used as criteria.
    benefit : list of bool
        True if larger is better for the criterion, False if smaller is better.
    weights : list of float, optional
        Criterion weights (normalised to sum 1). Equal weights by default.
    id : str, optional
        Column with the alternative's name (row index otherwise).
    n_sim : int
        If > 0, draw ``n_sim`` Dirichlet weight vectors and add ``p_top3``
        and ``p_rank1`` (share of draws in which the alternative is in the
        top three / first).
    seed : int

    Returns
    -------
    pandas.DataFrame sorted by ``closeness`` (descending) with ``rank``.
    Rows with missing criteria are dropped and listed in ``.attrs["excluded"]``.
    """
    criteria = list(criteria)
    benefit = np.asarray(benefit, dtype=bool)
    if len(criteria) != len(benefit):
        raise ValueError("criteria and benefit must have the same length")
    k = len(criteria)
    w = np.full(k, 1.0 / k) if weights is None else np.asarray(weights, float)
    if len(w) != k:
        raise ValueError("weights must have one value per criterion")
    w = w / w.sum()
    ids = data[id].astype(str) if id is not None else pd.Series(data.index.astype(str), index=data.index)
    X = data[criteria].astype(float)
    ok = ~X.isna().any(axis=1)
    excluded = ids[~ok].tolist()
    M = X[ok].to_numpy()
    names = ids[ok].to_numpy()
    c = _closeness(M, w, benefit)
    out = pd.DataFrame({"id": names, "closeness": c})
    if n_sim and n_sim > 0:
        rng = np.random.default_rng(seed)
        top3 = np.zeros(len(c))
        top1 = np.zeros(len(c))
        for W in rng.dirichlet(np.ones(k), size=int(n_sim)):
            r = (-_closeness(M, W, benefit)).argsort().argsort() + 1
            top3 += r <= 3
            top1 += r == 1
        out["p_top3"] = top3 / n_sim
        out["p_rank1"] = top1 / n_sim
    out = out.sort_values("closeness", ascending=False).reset_index(drop=True)
    out.insert(1, "rank", np.arange(1, len(out) + 1))
    out.attrs["excluded"] = excluded
    return out


def plot_topsis(x, ax=None, color="#2b6cb0"):
    """Horizontal bar chart of TOPSIS closeness (requires matplotlib)."""
    from ._plot import _plt

    plt = _plt()
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 0.4 * len(x) + 1.2))
    d = x.iloc[::-1]
    ax.barh(d["id"], d["closeness"], color=color)
    ax.set_xlabel("TOPSIS closeness")
    ax.set_xlim(0, 1)
    ax.spines[["top", "right"]].set_visible(False)
    return ax
