"""Single frozen analysis, split into synthetic and historical evidence."""

import json
from collections import Counter
from math import ceil
from pathlib import Path
from typing import Any

import numpy as np
import yaml  # type: ignore[import-untyped]

from increment.eda import wilson
from increment.ingestion import ARMS
from increment.samples import load_sample
from increment.splits import LOCK, digest

from . import cuped, diagnostics, frequentist, power, resampling


def plan(cfg: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    base, mde = cfg["baseline"], cfg["mde"]
    alpha, target, ratio = cfg["alpha"], cfg["power"], cfg["ratio"]
    nc, nt = power.binary_size(base, mde, alpha, target, ratio)
    continuous = power.welch_size(
        cfg["sd_control"], cfg["sd_treatment"], cfg["mean_mde"], alpha, target, ratio
    )
    curve = []
    for fraction in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
        c = ceil(nc * fraction)
        t = ceil(c * ratio)
        curve.append(
            {
                "n_control": c,
                "n_treatment": t,
                "power": power.binary_power(base, mde, c, t, alpha),
            }
        )
    sims = {}
    draws = cfg["simulations"]
    for label, effect in (("null", 0.0), ("alternative", mde)):
        rejected = power.simulate_rejections(base, effect, nc, nt, alpha, draws, rng)
        sims[label] = {
            "rejected": rejected,
            "rate": rejected / draws,
            "mc_interval": wilson(rejected, draws),
        }
    return {
        **cfg,
        "n_control": nc,
        "n_treatment": nt,
        "welch_counts": continuous,
        "curve": curve,
        "synthetic": sims,
    }


def analyze(root: Path) -> dict[str, Any]:
    settings = root / "configs/experiments.json"
    config = json.loads(settings.read_text())
    design = yaml.safe_load((root / "configs/experiment.yaml").read_text())
    seed = config["seed"]
    planning, observed, sim, adjusted = np.random.default_rng(seed).spawn(4)
    sample = config["historical_sample"]
    alpha = design["alpha"]
    r = config["resampling"]
    a = config["adjustment"]
    if (
        sample != "confirmatory"
        or a["cuped"] != "history"
        or a["regression"] != ["history", "recency"]
        or a["outcomes"] != ["conversion", "spend"]
        or alpha != 0.05
        or [design[k] for k in ("control", "primary", "secondary")] != list(ARMS)
        or design["multiplicity"] != "Holm"
    ):
        raise ValueError("Unexpected analysis design")
    sizing = plan(config["planning"], planning)
    demo = diagnostics.assign(
        [f"demo-{i}" for i in range(3000)],
        config["assignment_salt"],
        config["version"],
        config["allocation"],
        root / "artifacts/assignment_demo.json",
    )
    frame = load_sample(root, sample)
    quality = diagnostics.diagnose(
        frame, config["allocation"], seed, config["srm_alpha"], config["smd_review"]
    )
    if not quality["passed"]:
        raise ValueError(f"Confirmatory release blocked by {quality['issues']}")
    arms, effects = frequentist.compare(frame, alpha)
    boot = []
    adjusted_results = []
    for row in effects:
        arm, metric = row["arm"], row["metric"]
        pair = frame.loc[frame.assignment.isin([arm, ARMS[0]])]
        t = (pair.assignment == arm).to_numpy(dtype=float)
        y = pair[metric].to_numpy(dtype=float)
        x = pair[a["regression"]].to_numpy(dtype=float)
        stats = resampling.resample(
            y[t == 1], y[t == 0], r["replicates"], observed, alpha
        )
        if not np.isclose(stats["difference"], row["difference"]):
            raise ValueError("Resampling and analytical contrast do not align")
        boot.append({"arm": arm, "metric": metric, **stats})
        for result in cuped.adjust(y, t, x, alpha):
            adjusted_results.append({"arm": arm, "metric": metric, **result})
    sim_boot = [
        resampling.simulate(
            n,
            r["control"],
            p,
            r["simulation_trials"],
            r["simulation_draws"],
            sim,
            alpha,
        )
        for n in r["simulation_sizes"]
        for p in r["treatments"]
    ]
    sim_adjusted = [
        row
        for rho in a["correlations"]
        for effect in a["effects"]
        for row in cuped.simulate(
            a["n_per_arm"], a["simulation_trials"], rho, effect, adjusted
        )
    ]
    return {
        "version": config["version"],
        "config_sha256": digest(settings),
        "design_sha256": digest(root / LOCK),
        "snapshot_sha256": design["snapshot_sha256"],
        "split": sample,
        "n": len(frame),
        "seed": seed,
        "power": sizing,
        "assignment_demo": dict(Counter(demo)),
        "diagnostics": quality,
        "arms": arms,
        "effects": effects,
        "resampling": boot,
        "adjustment": adjusted_results,
        "synthetic": {"resampling": sim_boot, "adjustment": sim_adjusted},
        "settings": config,
    }
