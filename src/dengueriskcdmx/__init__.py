from ._data import (
    ae_raster_path,
    load_ae_aegypti,
    load_aoi,
    read_raster,
)
from ._metrics import metrics_class
from ._taylor import plot_taylor, taylor_stats
from ._topsis import plot_topsis, topsis_rank

__version__ = "0.1.0"
__all__ = [
    "load_aoi",
    "load_ae_aegypti",
    "ae_raster_path",
    "read_raster",
    "metrics_class",
    "topsis_rank",
    "plot_topsis",
    "taylor_stats",
    "plot_taylor",
    "__version__",
]
