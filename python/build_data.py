"""Computes the numbers and charts used in the articles and writes them to src/generated/.

    npm run data        (uv run --with numpy python python/build_data.py)

Run it after changing a formula or an input here; the site build only reads the files it writes.
"""
import json
import math
from pathlib import Path

import stats
from charts import ACC, ACC2, INK, line_chart

OUT = Path(__file__).resolve().parent.parent / "src" / "generated"
LOG_TICKS = [(1, "1"), (10, "10"), (100, "100"), (1000, "1,000")]


def pct(x, d=1):
    if x > 1 - 0.5 * 10 ** -(d + 2):
        return "above " + f"{100 - 10 ** -d:.{d}f}%"
    return f"{100 * x:.{d}f}%"


def minus(x):
    """A number with a typographic minus sign."""
    return str(x).replace("-", "−")


def deflated_sharpe():
    q_daily, years = 252, 5
    ns = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
    # The worked example of Bailey & Lopez de Prado (2014), section 5.
    ex = dict(sr_ann=2.5, q=250, t=1250, n=100, var_ann=0.5, skew=-3, kurt=10)

    t = years * q_daily
    v_ann = q_daily / t  # variance of the annualised Sharpe estimate of noise: q/T
    formula = {n: stats.expected_max_sr(n, v_ann) for n in ns}
    sim = stats.simulate_best(ns, years=years, q=q_daily)
    gap = max(abs(formula[n] - sim[n]) for n in ns if n > 1)
    best = line_chart(
        [dict(name="Formula", xy=[(n, formula[n]) for n in ns if n > 1], color=ACC, label_at=None),
         dict(name="Simulation", xy=[(n, sim[n]) for n in ns], color=INK, width=0, dots=True, label_at=None)],
        x_range=(1, 1000), y_range=(-.2, 1.6), x_log=True, x_ticks=LOG_TICKS,
        y_ticks=[(0, "0"), (.5, "0.5"), (1, "1.0"), (1.5, "1.5")],
        x_label="Number of strategies tried (log scale)", y_label="Best annualised Sharpe ratio",
        marks=[(100, formula[100], f"{formula[100]:.2f} for 100 tries", "end", -12)],
        legend=[("Formula", ACC, "line"), ("Simulation", INK, "dot")], mr=40)

    # PSR against zero for an annualised Sharpe ratio of 1 by track-record length, frequency and tails
    psr_rows = [[f"{y} year" + ("s" if y > 1 else "")]
                + [pct(stats.psr(1 / math.sqrt(q), 0, y * q, skew, kurt)) for q, skew, kurt in
                   [(252, 0, 3), (12, 0, 3), (12, -1, 6), (12, -2, 10)]] for y in (1, 3, 5, 10)]

    q = ex["q"]
    sr_p, v_p = ex["sr_ann"] / math.sqrt(q), ex["var_ann"] / q

    def dsr(n):
        return stats.dsr(sr_p, ex["t"], n, v_p, ex["skew"], ex["kurt"])
    sr0 = stats.expected_max_sr(ex["n"], v_p)
    grid = [1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 70, 100, 150, 200, 300, 500, 700, 1000]
    cross = next(n for n in range(1, 10_000) if dsr(n) < .95)
    curve = line_chart(
        [dict(name="DSR", xy=[(n, dsr(n)) for n in grid], color=ACC),
         dict(name="95% bar", xy=[(1, .95), (1000, .95)], color=ACC2, dash=True, width=1.6)],
        x_range=(1, 1000), y_range=(.6, 1.0), x_log=True, x_ticks=LOG_TICKS,
        y_ticks=[(.6, "0.6"), (.7, "0.7"), (.8, "0.8"), (.9, "0.9"), (1.0, "1.0")],
        x_label="Number of independent trials N (log scale)", y_label="Deflated Sharpe ratio",
        marks=[(cross, dsr(cross), f"below 95% from N = {cross}", "end", 22), (100, dsr(100), f"{dsr(100):.3f} at N = 100", "start", -12)])
    data = dict(
        years=years, days=f"{t:,}", variance=f"{v_ann:.2f}", gap=f"{gap:.2f}",
        sim={str(n): f"{x:.2f}" for n, x in sim.items()}, formula={str(n): f"{x:.2f}" for n, x in formula.items()},
        psrRows=psr_rows,
        example=dict(sr=str(ex["sr_ann"]), days=f"{ex['t']:,}", n=ex["n"], variance=str(ex["var_ann"]), skew=minus(ex["skew"]),
                     kurt=ex["kurt"], psr=pct(stats.psr(sr_p, 0, ex["t"], ex["skew"], ex["kurt"]), 2), sr0=f"{sr0:.4f}",
                     sr0Annual=f"{sr0 * math.sqrt(q):.2f}", dsr=f"{dsr(100):.4f}", dsrPct=pct(dsr(100))))
    return data, {"deflated-sharpe-best-of-n": best, "deflated-sharpe-curve": curve}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data, figures = deflated_sharpe()
    (OUT / "deflated-sharpe.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    for name, svg in figures.items():
        (OUT / f"{name}.svg").write_text(svg + "\n")
    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
