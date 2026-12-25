"""The statistics behind the Sharpe ratio notes and the calculator, in plain Python.

Formulas: Bailey & Lopez de Prado (2012) for the probabilistic Sharpe ratio, Bailey & Lopez de Prado (2014) for the
expected maximum Sharpe ratio under N trials and the deflated Sharpe ratio. Sharpe ratios inside the formulas are
per period (not annualised); kurtosis is the raw fourth moment ratio (3 for a normal distribution).
"""
import math
from statistics import NormalDist

N01 = NormalDist()
EULER_GAMMA = 0.5772156649015329


def psr(sr, sr_star, t, skew=0.0, kurt=3.0):
    """Probability that the true per-period Sharpe ratio exceeds sr_star, given an estimate sr from t observations."""
    denom = math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    return N01.cdf((sr - sr_star) * math.sqrt(t - 1) / denom)


def expected_max_sr(n, var_sr):
    """Expected maximum of n Sharpe ratio estimates with true value zero and cross-trial variance var_sr."""
    if n <= 1:
        return 0.0
    return math.sqrt(var_sr) * ((1 - EULER_GAMMA) * N01.inv_cdf(1 - 1 / n) + EULER_GAMMA * N01.inv_cdf(1 - 1 / (n * math.e)))


def dsr(sr, t, n, var_sr, skew=0.0, kurt=3.0):
    """Deflated Sharpe ratio: the PSR evaluated at the expected maximum of n zero-skill trials."""
    return psr(sr, expected_max_sr(n, var_sr), t, skew, kurt)


def simulate_best(ns, years=5, q=252, reps=400, seed=7):
    """Monte Carlo: for each n, the mean of the best annualised Sharpe ratio among n strategies of pure noise."""
    import numpy as np
    rng = np.random.default_rng(seed)
    t = years * q
    top = max(ns)
    best = {n: [] for n in ns}
    for _ in range(reps):
        r = rng.standard_normal((top, t), dtype=np.float32)
        sr = r.mean(1) / r.std(1, ddof=1) * math.sqrt(q)
        for n in ns:
            best[n].append(float(sr[:n].max()))
    return {n: sum(v) / len(v) for n, v in best.items()}
