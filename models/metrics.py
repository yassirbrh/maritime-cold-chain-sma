from pathlib import Path
import pandas as pd


def jain_index(values):
    values = [max(0, value) for value in values]
    denominator = len(values) * sum(v ** 2 for v in values)

    if denominator == 0:
        return float("nan")

    return sum(values) ** 2 / denominator


def price_of_anarchy(optimal_utility, nash_utility):
    if nash_utility <= 0:
        return float("nan")

    return optimal_utility / nash_utility


def evaluate_allocations(reefers, allocations):
    return sum(
        r.evaluate_utility(
            r.temperature,
            r.external_temperature,
            allocations[int(r.prefix.split("/")[-1])]
        )
        for r in reefers
    )


def collect_metrics(reefers, dt_hours=1):
    details = []

    for r in reefers:
        u = r.utility_function
        violation = u.thermal_violation(r.temperature)

        satisfaction = (
            100 - u.weight * violation - u.cost * r.power
        )

        details.append({
            "agent": r.agent_id,
            "temperature": r.temperature,
            "power_kw": r.power,
            "energy_kwh": r.power * dt_hours,
            "violation": violation,
            "weighted_violation": u.weight * violation * dt_hours,
            "violation_hours": dt_hours if violation > 1e-8 else 0,
            "utility": satisfaction
        })

    summary = {
        "energy_kwh": sum(d["energy_kwh"] for d in details),
        "weighted_violation": sum(d["weighted_violation"] for d in details),
        "violation_hours": sum(d["violation_hours"] for d in details),
        "global_utility": sum(d["utility"] for d in details),
        "jain_index": jain_index([d["utility"] for d in details])
    }

    return summary, details


def save_csv(rows, filename):
    path = Path("results") / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)
