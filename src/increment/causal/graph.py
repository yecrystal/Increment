"""Check identification before attempting observational adjustment."""

from typing import Any


def identify(hidden: bool = False, randomized: bool = False) -> list[str] | None:
    import networkx as nx  # type: ignore[import-untyped]
    from dowhy.causal_identifier import EstimandType, identify_effect_auto

    edges = [("X", "Y"), ("T", "Y"), ("T", "V"), ("V", "Y"), ("T", "S"), ("Y", "S")]
    if not randomized:
        edges.append(("X", "T"))
    if hidden:
        edges.extend([("U", "T"), ("U", "Y")])
    estimand: Any = identify_effect_auto(
        nx.DiGraph(edges),
        ["T"],
        ["Y"],
        ["X", "T", "Y", "V", "S"],
        EstimandType.NONPARAMETRIC_ATE,
    )
    if estimand.estimands.get("backdoor") is None:
        return None
    return sorted(str(x) for x in estimand.get_backdoor_variables())


def review() -> dict[str, list[str] | None]:
    result = {
        "randomized": identify(randomized=True),
        "measured": identify(),
        "hidden": identify(hidden=True),
    }
    if result != {"randomized": [], "measured": ["X"], "hidden": None}:
        raise ValueError("Unexpected identification result. Stop and review DAG.")
    return result
