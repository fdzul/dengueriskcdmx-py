"""Classification metrics for presence / pseudo-absence models."""
from __future__ import annotations

import numpy as np
import pandas as pd


def _rankdata(x):
    """Average ranks (ties share the mean rank)."""
    return pd.Series(np.asarray(x, dtype=float)).rank(method="average").to_numpy()


def _auc(y, p):
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    r = _rankdata(p)
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def _average_precision(y, p):
    """Average precision (step-wise, ties handled by distinct thresholds)."""
    if y.sum() == 0:
        return np.nan
    order = np.argsort(-p, kind="mergesort")
    ps, ys = p[order], y[order]
    last = np.r_[np.where(np.diff(ps) != 0)[0], len(ps) - 1]
    tp = np.cumsum(ys)[last]
    prec = tp / (last + 1)
    rec = tp / ys.sum()
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def _boyce(y, p, n_bins=100):
    """Continuous Boyce index (Hirzel et al. 2006): Spearman correlation
    between the predicted-to-expected ratio and the suitability."""
    pres = p[y == 1]
    if len(pres) == 0:
        return np.nan
    lo, hi = float(np.min(p)), float(np.max(p))
    if hi == lo:
        return np.nan
    width = 0.1 * (hi - lo)
    centers = np.linspace(lo, hi - width, n_bins)
    pe, mids = [], []
    for c in centers:
        a, b = c, c + width
        in_pres = ((pres >= a) & (pres <= b)).mean()
        in_all = ((p >= a) & (p <= b)).mean()
        if in_all > 0:
            pe.append(in_pres / in_all)
            mids.append(c + width / 2)
    if len(pe) < 3 or np.std(pe) == 0:
        return np.nan
    return float(np.corrcoef(_rankdata(mids), _rankdata(pe))[0, 1])


def _youden_threshold(y, p):
    best, best_t = -np.inf, 0.5
    for t in np.unique(p):
        pred = p >= t
        sens = (pred & (y == 1)).sum() / max((y == 1).sum(), 1)
        spec = (~pred & (y == 0)).sum() / max((y == 0).sum(), 1)
        if sens + spec - 1 > best:
            best, best_t = sens + spec - 1, float(t)
    return best_t


def metrics_class(y_true, y_prob, threshold=0.5):
    """Evaluate a binary presence / absence model.

    Parameters
    ----------
    y_true : array-like of {0, 1}
        Observed class (1 = presence).
    y_prob : array-like of float
        Predicted probability of presence.
    threshold : float or ``"youden"``
        Cut-off to turn probabilities into classes. ``"youden"`` picks the
        value that maximises sensitivity + specificity - 1.

    Returns
    -------
    pandas.DataFrame
        One row per metric (columns ``metric`` and ``value``): auc, pr_auc,
        brier, boyce, sensitivity, specificity, tss, accuracy,
        balanced_accuracy, kappa, threshold, tp, fp, tn, fn.
        Threshold-free metrics: auc, pr_auc, brier, boyce.
    """
    y = np.asarray(y_true).astype(int).ravel()
    p = np.asarray(y_prob, dtype=float).ravel()
    if y.shape != p.shape:
        raise ValueError("y_true and y_prob must have the same length")
    if not set(np.unique(y)) <= {0, 1}:
        raise ValueError("y_true must contain only 0 and 1")
    ok = ~np.isnan(p)
    y, p = y[ok], p[ok]
    if threshold == "youden":
        thr = _youden_threshold(y, p)
    else:
        thr = float(threshold)
    pred = (p >= thr).astype(int)
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    n = tp + fp + tn + fn
    sens = tp / (tp + fn) if (tp + fn) else np.nan
    spec = tn / (tn + fp) if (tn + fp) else np.nan
    acc = (tp + tn) / n if n else np.nan
    po = acc
    pe = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / n**2 if n else np.nan
    kappa = (po - pe) / (1 - pe) if n and pe != 1 else np.nan
    out = {
        "auc": _auc(y, p),
        "pr_auc": _average_precision(y, p),
        "brier": float(np.mean((p - y) ** 2)),
        "boyce": _boyce(y, p),
        "sensitivity": sens,
        "specificity": spec,
        "tss": sens + spec - 1,
        "accuracy": acc,
        "balanced_accuracy": (sens + spec) / 2,
        "kappa": kappa,
        "threshold": thr,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
    }
    return pd.DataFrame({"metric": list(out), "value": list(out.values())})
