# Model evaluation

Python counterparts of the evaluation helpers of the R package. They are
**descriptive tools**, not model-selection criteria.

```python
import dengueriskcdmx as d

d.metrics_class(y_true, y_prob, threshold="youden")   # AUC, PR-AUC, Brier, Boyce, TSS, kappa...
ranking = d.topsis_rank(table, ["auc", "brier"], [True, False], id="model", n_sim=1000)
d.plot_topsis(ranking)
stats = d.taylor_stats(df, model="model", obs="obs", pred="pred")
d.plot_taylor(stats)
```

Plots need matplotlib: `pip install "dengueriskcdmx[plot]"`.

Values can differ slightly from the R implementations (yardstick / tidysdm),
for example in the Boyce index binning.
