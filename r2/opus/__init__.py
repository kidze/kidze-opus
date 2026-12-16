"""kidze-opus: crypto strategy tournament on 5m perp candles.

Importing this package lowers the process priority (the PC also runs live trading engines)
and caps numeric thread pools. Import `opus` BEFORE numpy/pandas in every script.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), ".numba_cache"))

try:
    import psutil

    _p = psutil.Process()
    if os.name == "nt":
        _p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    else:
        _p.nice(10)
except Exception:  # pragma: no cover - priority is best effort
    pass
