from scipy.optimize import linprog


def reefer_id(reefer):
    return int(reefer.prefix.split("/")[-1])


def limit_power(allocations, capacity):
    total = sum(allocations.values())

    if total > capacity and total > 0:
        return {
            i: p * capacity / total
            for i, p in allocations.items()
        }

    return allocations


# S1 : Without coordination
def uncoordinated(reefers, capacity):
    demands = {
        reefer_id(r): r.calculate_demand(0)
        for r in reefers
    }

    return limit_power(demands, capacity)


# S2 : Generalized Nash equilibrium
def nash(reefers, capacity, worst=False):

    def marginal_gain(r):
        u = r.utility_function
        return u.weight * u.thermal_model.beta - u.cost

    ordered = sorted(
        reefers,
        key=marginal_gain if worst else reefer_id
    )

    allocations = {}

    for r in ordered:
        remaining = max(0, capacity - sum(allocations.values()))

        allocations[reefer_id(r)] = r.select_best_action(
            r.temperature,
            r.external_temperature,
            min(r.max_power, remaining),
            0
        )

    return allocations


# S4 : Centralized social optimum
def centralized_optimum(reefers, capacity):
    n = len(reefers)

    objective = [
        r.utility_function.cost for r in reefers
    ] + [
        r.utility_function.weight for r in reefers
    ]

    A = [[1] * n + [0] * n]
    b = [capacity]

    for i, r in enumerate(reefers):
        u = r.utility_function
        t0 = r.model.predict(
            r.temperature, r.external_temperature, 0
        )

        upper = [0.0] * (2 * n)
        upper[i] = -r.model.beta
        upper[n + i] = -1
        A.append(upper)
        b.append(u.t_max - t0)

        lower = [0.0] * (2 * n)
        lower[i] = r.model.beta
        lower[n + i] = -1
        A.append(lower)
        b.append(t0 - u.t_min)

    bounds = [
        (0, r.max_power) for r in reefers
    ] + [(0, None)] * n

    result = linprog(
        objective, A_ub=A, b_ub=b,
        bounds=bounds, method="highs"
    )

    if not result.success:
        raise RuntimeError(result.message)

    return limit_power({
        reefer_id(r): float(result.x[i])
        for i, r in enumerate(reefers)
    }, capacity)
