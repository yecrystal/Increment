"""The dashboard must run from reviewed aggregates alone, including in CI."""

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from increment import evidence

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app/streamlit_app.py"


def test_verify_artifacts_and_fail_closed(tmp_path):
    for name in evidence.REPORTS:
        assert evidence.aggregate(ROOT, name)
    folder = tmp_path / "reports"
    folder.mkdir()
    (folder / "manifest.json").write_bytes(
        (ROOT / "reports/manifest.json").read_bytes()
    )
    with pytest.raises(FileNotFoundError):
        evidence.aggregate(tmp_path, "experiments")
    (folder / "experiments.json").write_text("{}")
    with pytest.raises(ValueError, match="Unverified"):
        evidence.aggregate(tmp_path, "experiments")
    with pytest.raises(ValueError, match="Unknown"):
        evidence.aggregate(ROOT, "../data/raw")


def test_missing_results_show_status(monkeypatch):
    def unavailable(*args):
        raise FileNotFoundError

    monkeypatch.setattr(evidence, "aggregate", unavailable)
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    assert "unavailable" in app.warning[0].value
    assert not app.metric


def test_dashboard_matches_saved_evidence():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception and not app.warning
    results = evidence.aggregate(ROOT, "experiments")
    assert app.metric[0].value == f"{results['n']:,}"
    assert app.metric[1].value == f"{100 * results['effects'][0]['difference']:+.2f} pp"
    app.radio[0].set_value("Spend").run()
    assert app.metric[1].value.endswith(f"{results['effects'][2]['difference']:+.2f}")
    for name in ("Diagnostics", "Causal models", "Uplift", "Policy"):
        app.segmented_control[0].set_value(name).run()
        assert not app.exception and not app.warning and app.metric
    policies = evidence.aggregate(ROOT, "targeting")
    base = next(
        p
        for p in policies["policies"]
        if p["model"] == "uplift"
        and p["cap"] == policies["coverage"]
        and p["cost"] == policies["cost"]
    )
    assert app.metric[0].value == f"{base['k']:,} of {policies['n']:,}"
    app.selectbox[0].set_value(0.1).run()
    assert app.metric[1].value == f"${int(policies['n'] * 0.1) * policies['cost']:,.2f}"
    app.segmented_control[0].set_value("Design").run()
    assert app.metric[0].value == f"{results['power']['n_control']:,}"
    app.number_input[1].set_value(0.0).run()
    assert app.warning and not app.metric and not app.exception


def test_frozen_policy_files_and_results_match():
    frozen = ROOT / "experiments/uplift/freeze.json"
    policy = evidence.aggregate(ROOT, "targeting")
    assert policy["freeze_sha256"] == evidence.digest(frozen)
    definition = json.loads(frozen.read_text())
    assert policy["selected"] == definition["selected"]
    for path, checksum in definition["hashes"].items():
        assert evidence.digest(ROOT / path) == checksum
    for p in policy["policies"]:
        if p["model"] != "all":
            assert p["k"] <= int(p["cap"] * policy["n"])
        assert p["net"] == pytest.approx(
            p["gain"] * policy["value"] - p["cost"] * p["coverage"]
        )
