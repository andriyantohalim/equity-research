"""Small deterministic helpers; callers must verify source, scope and period comparability."""
import math


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Expected a finite numeric observation")
    return float(value)


def growth(start, end):
    """Decimal change for nonnegative levels with a strictly positive baseline."""
    start, end = _number(start), _number(end)
    if start <= 0 or end < 0:
        raise ValueError("Growth requires positive baseline and nonnegative endpoint")
    result = end / start - 1
    if not math.isfinite(result):
        raise ValueError("Growth result is not finite")
    return result


def cagr(start, end, years):
    """Annualized decimal change; forecast inputs remain assumptions."""
    years = _number(years)
    if years <= 0:
        raise ValueError("Years must be positive")
    rate = growth(start, end)
    try:
        result = (1 + rate) ** (1 / years) - 1
    except OverflowError as exc:
        raise ValueError("CAGR result is not finite") from exc
    if not math.isfinite(result):
        raise ValueError("CAGR result is not finite")
    return result


def supply_demand_gap(supply, demand):
    """Positive means excess supply, negative means shortage; same units/period."""
    supply, demand = _number(supply), _number(demand)
    if min(supply, demand) < 0:
        raise ValueError("Supply and demand must be nonnegative")
    return supply - demand
