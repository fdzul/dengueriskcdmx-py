import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import pytest

import dengueriskcdmx as d


@pytest.fixture
def xy():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 500)
    p = np.clip(0.3 * y + rng.normal(0.35, 0.2, 500), 0, 1)
    return y, p


def m(df):
    return dict(zip(df["metric"], df["value"]))


def test_metrics_perfect():
    y = np.array([0, 0, 1, 1])
    r = m(d.metrics_class(y, np.array([0.1, 0.2, 0.8, 0.9])))
    assert r["auc"] == 1 and r["tss"] == 1 and r["kappa"] == 1 and r["pr_auc"] == 1


def test_metrics_vs_sklearn(xy):
    from sklearn import metrics as sk
    y, p = xy
    r = m(d.metrics_class(y, p))
    assert r["auc"] == pytest.approx(sk.roc_auc_score(y, p))
    assert r["pr_auc"] == pytest.approx(sk.average_precision_score(y, p))
    assert r["brier"] == pytest.approx(sk.brier_score_loss(y, p))
    assert r["kappa"] == pytest.approx(sk.cohen_kappa_score(y, p >= 0.5))
    assert r["balanced_accuracy"] == pytest.approx(sk.balanced_accuracy_score(y, p >= 0.5))


def test_metrics_youden_and_errors(xy):
    y, p = xy
    assert m(d.metrics_class(y, p, "youden"))["tss"] >= m(d.metrics_class(y, p))["tss"]
    with pytest.raises(ValueError):
        d.metrics_class([0, 2], [0.1, 0.2])


def test_topsis():
    df = pd.DataFrame({"m": list("ABC"), "auc": [.9, .8, .7], "brier": [.1, .2, .3]})
    r = d.topsis_rank(df, ["auc", "brier"], [True, False], id="m", n_sim=200)
    assert r["id"].iloc[0] == "A" and r["rank"].tolist() == [1, 2, 3]
    assert {"p_top3", "p_rank1"} <= set(r.columns)
    assert r["p_rank1"].iloc[0] == 1.0


def test_topsis_excluded():
    df = pd.DataFrame({"m": list("AB"), "x": [1, np.nan], "y": [1, 2]})
    assert d.topsis_rank(df, ["x", "y"], [True, True], id="m").attrs["excluded"] == ["B"]


def test_taylor_and_plots(xy):
    y, p = xy
    df = pd.DataFrame({"model": ["a"] * 500 + ["b"] * 500,
                       "obs": np.r_[y, y], "pred": np.r_[p, np.clip(p * 0.8, 0, 1)]})
    s = d.taylor_stats(df)
    assert set(s["model"]) == {"a", "b"}
    assert (s["crmse_norm"] >= 0).all()
    assert s.loc[s.model == "a", "sd_norm"].iloc[0] == pytest.approx(
        np.std(p, ddof=1) / np.std(y, ddof=1))
    d.plot_taylor(s)
    d.plot_topsis(d.topsis_rank(pd.DataFrame({"a": [1, 2], "b": [2, 1]}), ["a", "b"], [True, True]))
