"""Prospective two-sided design. Ratio always means treatment over control."""

import argparse
from collections.abc import Callable
from math import ceil, isfinite
from statistics import NormalDist

import numpy as np
from scipy.stats import nct, t
from statsmodels.stats.proportion import power_proportions_2indep


def _design(alpha: float, power: float, ratio: float) -> None:
    if not (0 < alpha < power < 1 and isfinite(ratio) and ratio > 0):
        raise ValueError("Require 0 < alpha < power < 1 and positive finite ratio")


def _rates(baseline: float, mde: float) -> None:
    if not 0 < baseline < baseline + mde < 1:
        raise ValueError(
            "Require positive absolute MDE with both rates strictly in (0,1)"
        )


def _search(ratio: float, enough: Callable[[int], bool]) -> tuple[int, int]:
    low, high = 1, 2
    while not enough(high):
        low, high = high, 2 * high
    while high - low > 1:
        mid = (high + low) // 2
        if enough(mid):
            high = mid
        else:
            low = mid
    return high, ceil(high * ratio)


def binary_power(
    baseline: float, mde: float, n_control: int, n_treatment: int, alpha: float = 0.05
) -> float:
    _rates(baseline, mde)
    if n_control < 2 or n_treatment < 2 or not 0 < alpha < 1:
        raise ValueError("Require two observations per group and alpha in (0,1)")
    return float(
        power_proportions_2indep(
            mde,
            baseline,
            n_treatment,
            ratio=n_control / n_treatment,
            alpha=alpha,
            return_results=False,
        )
    )


def binary_size(
    baseline: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
) -> tuple[int, int]:
    """Invert the pooled-null normal power approximation for a risk difference."""
    _design(alpha, power, ratio)
    _rates(baseline, mde)

    def enough(n: int) -> bool:
        if max(n, n * ratio) > 2**53:
            raise ValueError("Requested design exceeds reliable count precision")
        nt = ceil(n * ratio)
        return nt >= 2 and binary_power(baseline, mde, n, nt, alpha) >= power

    return _search(ratio, enough)


def welch_size(
    sd_control: float,
    sd_treatment: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
) -> tuple[int, int]:
    """Approximate power via noncentral t with planned Satterthwaite df."""
    _design(alpha, power, ratio)
    if not all(isfinite(x) and x > 0 for x in (sd_control, sd_treatment, mde)):
        raise ValueError("Expected finite positive SDs and MDE")

    def enough(n: int) -> bool:
        if max(n, n * ratio) > 2**53:
            raise ValueError("Requested design exceeds reliable count precision")
        nt = ceil(n * ratio)
        if nt < 2:
            return False
        a, b = sd_control**2 / n, sd_treatment**2 / nt
        df = (a + b) ** 2 / (a * a / (n - 1) + b * b / (nt - 1))
        critical = t.isf(alpha / 2, df)
        nc = mde / (a + b) ** 0.5
        return bool(nct.sf(critical, df, nc) + nct.cdf(-critical, df, nc) >= power)

    return _search(ratio, enough)


def simulate_rejections(
    baseline: float,
    effect: float,
    n_control: int,
    n_treatment: int,
    alpha: float,
    draws: int,
    rng: np.random.Generator,
) -> int:
    """Simulate the two-sided pooled z test, keeping zero-variance ties."""
    if not (
        0 < baseline < 1
        and 0 < baseline + effect < 1
        and 0 < alpha < 1
        and min(n_control, n_treatment, draws) > 0
    ):
        raise ValueError("Invalid simulation inputs")
    c = rng.binomial(n_control, baseline, draws)
    t_events = rng.binomial(n_treatment, baseline + effect, draws)
    pooled = (c + t_events) / (n_control + n_treatment)
    threshold = -NormalDist().inv_cdf(alpha / 2) * np.sqrt(
        pooled * (1 - pooled) * (1 / n_control + 1 / n_treatment)
    )
    return int(
        np.count_nonzero(np.abs(t_events / n_treatment - c / n_control) > threshold)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plan a single two-sided contrast")
    parser.add_argument("--baseline", type=float, required=True)
    parser.add_argument(
        "--mde", type=float, required=True, help="Absolute risk increase, e.g. 0.005"
    )
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--power", type=float, default=0.80)
    parser.add_argument("--ratio", type=float, default=1.0)
    args = parser.parse_args()
    try:
        control, treatment = binary_size(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Prospective design · control {control:,} · treatment {treatment:,}")
    if min(control, treatment) * min(args.baseline, 1 - args.mde - args.baseline) < 5:
        print("Sparse expected cells. Verify the approximation by simulation.")
