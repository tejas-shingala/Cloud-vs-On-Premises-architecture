"""Latency simulation (campus users -> data system)."""
import numpy as np
import pandas as pd
from config import ASSUMPTIONS as A


def simulate_latency(n=10_000, seed=7):
    rng = np.random.default_rng(seed)
    out = {}
    for name, key in (("Cloud", "cloud"), ("On-Premises", "onprem")):
        o = A["ops"][key]
        out[name] = rng.lognormal(np.log(o["latency_median_ms"]), o["latency_sigma"], n)
    return pd.DataFrame(out)


def latency_summary(df):
    return pd.DataFrame({
        "mean_ms": df.mean().round(1),
        "p95_ms": df.quantile(0.95).round(1),
        "p99_ms": df.quantile(0.99).round(1),
    })
