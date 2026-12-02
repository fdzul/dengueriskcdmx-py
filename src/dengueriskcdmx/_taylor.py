"""Taylor diagram statistics and plot."""
from __future__ import annotations

import numpy as np
import pandas as pd


def taylor_stats(data, model="model", obs="obs", pred="pred"):
    """Taylor-diagram statistics per model.

    Returns a DataFrame with ``model``, ``r`` (Pearson), ``sd_pred``,
    ``sd_obs``, ``sd_norm`` (= sd_pred / sd_obs) and ``crmse_norm``
    (centred RMS difference divided by sd_obs).
    """
    rows = []
    for name, g in data.groupby(model, sort=False):
        g = g[[obs, pred]].dropna()
        o = g[obs].to_numpy(float)
        p = g[pred].to_numpy(float)
        so, sp = o.std(ddof=1), p.std(ddof=1)
        r = np.corrcoef(o, p)[0, 1]
        sn = sp / so
        rows.append({
            "model": name, "r": r, "sd_pred": sp, "sd_obs": so, "sd_norm": sn,
            "crmse_norm": float(np.sqrt(max(1 + sn**2 - 2 * sn * r, 0))),
        })
    return pd.DataFrame(rows)


def plot_taylor(stats, rmax=None, ax=None):
    """Taylor diagram (requires matplotlib)."""
    from ._plot import _plt

    plt = _plt()
    rmax = rmax or max(1.25, float(stats["sd_norm"].max()) * 1.1)
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 5))
    th = np.linspace(0, np.pi / 2, 200)
    ax.plot(rmax * np.cos(th), rmax * np.sin(th), color="grey", lw=0.8)
    for s in np.arange(0.25, rmax, 0.25):
        ax.plot(s * np.cos(th), s * np.sin(th), color="lightgrey", lw=0.5)
    for rr in np.arange(0.1, 1.0, 0.1):
        ax.plot([0, rmax * rr], [0, rmax * np.sqrt(1 - rr**2)], color="lightgrey", lw=0.5)
        ax.text(1.02 * rmax * rr, 1.02 * rmax * np.sqrt(1 - rr**2), f"{rr:.1f}", fontsize=7)
    phi = np.linspace(0, 2 * np.pi, 400)
    for d in np.arange(0.25, rmax + 1, 0.25):
        x, y = 1 + d * np.cos(phi), d * np.sin(phi)
        m = (x >= 0) & (y >= 0) & (np.hypot(x, y) <= rmax)
        ax.plot(np.where(m, x, np.nan), np.where(m, y, np.nan), "--", color="#c05621", lw=0.5)
    ax.plot(1, 0, "D", color="black", label="Observed")
    for _, s in stats.iterrows():
        ax.plot(s["sd_norm"] * s["r"], s["sd_norm"] * np.sqrt(max(1 - s["r"] ** 2, 0)),
                "o", ms=8, label=s["model"])
    ax.set_xlim(0, rmax * 1.08)
    ax.set_ylim(0, rmax * 1.08)
    ax.set_aspect("equal")
    ax.set_xlabel("Standard deviation (normalised)")
    ax.text(0.7 * rmax, 0.75 * rmax, "Correlation", rotation=-45, fontsize=8, color="grey")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    return ax
