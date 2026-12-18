"""Budget rules for equal costs and small integer-cost portfolios."""

from math import floor

import numpy as np

from increment.uplift.meta_learners import Array, Index


def slots(ranked_effect: Array, value: float, cost: float, cap: float) -> int:
    """Allow unused slots. Zero predicted net value means no contact."""
    if (
        not 0 <= cap <= 1
        or not np.isfinite([value, cost]).all()
        or cost < 0
        or value <= 0
        or not np.isfinite(ranked_effect).all()
        or np.any(np.diff(ranked_effect) > 0)
    ):
        raise ValueError("Invalid economics or ranking")
    return min(
        floor(cap * len(ranked_effect)),
        int(np.count_nonzero(value * ranked_effect > cost)),
    )


def variable_cost(
    effect: Array, value: int, cost: Index, budget: int, *, greedy: bool = False
) -> Index:
    """0/1 knapsack or feasible value-density baseline, prices in integer cents."""
    if (
        not isinstance(budget, int)
        or budget < 0
        or not np.issubdtype(cost.dtype, np.integer)
        or effect.shape != cost.shape
        or cost.ndim != 1
        or np.any(cost <= 0)
        or value <= 0
        or not np.isfinite(value)
        or not np.isfinite(effect).all()
        or np.max(abs(effect), initial=0) > 1
    ):
        raise ValueError("Invalid budget, costs, effects or value")
    benefit = value * effect - cost
    chosen = []
    if greedy:
        for i in np.argsort(-benefit / cost, kind="stable"):
            if cost[i] <= budget and benefit[i] > 0:
                chosen.append(i)
                budget -= int(cost[i])
    else:
        # Sparse dynamic program. Do not re-use an item within the same step.
        states: dict[int, tuple[float, tuple[int, ...]]] = {0: (0.0, ())}
        for i, c in enumerate(cost):
            if benefit[i] <= 0:
                continue
            for used, (net, items) in list(states.items()):
                new = used + int(c)
                if new <= budget and net + benefit[i] > states.get(new, (0.0, ()))[0]:
                    states[new] = (net + float(benefit[i]), (*items, i))
        chosen = list(max(states.values(), key=lambda state: state[0])[1])
    return np.array(chosen, dtype=np.int64)
