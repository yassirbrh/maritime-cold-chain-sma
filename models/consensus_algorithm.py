from time import monotonic


class ConsensusAlgorithm:

    def __init__(self, eta=0.1, max_iterations=50):
        self.eta = eta
        self.max_iterations = max_iterations
        self.round_id = 0
        self.last_allocations = {}

    def solve(self, ship, reefers):

        ship.lambda_price = 0.0
        capacity = ship.total_power
        history = []
        low = None
        high = None
        allocations = self.last_allocations.copy()
        status = "fallback"

        for _ in range(self.max_iterations):

            self.round_id += 1
            ship.broadcast_price(self.round_id)

            for reefer in reefers:
                reefer.step()

            deadline = monotonic() + 5

            while len(ship.demands) < len(reefers):
                remaining = deadline - monotonic()

                if remaining <= 0:
                    break

                ship.step(timeout=remaining)

            if len(ship.demands) != len(reefers):
                status = "timeout"
                break

            demands = ship.demands.copy()
            total = sum(demands.values())
            price = ship.lambda_price
            allocations = demands.copy()

            history.append({
                "iteration": self.round_id,
                "lambda": price,
                "demand": total,
                "capacity": capacity
            })

            if total <= capacity and (
                price <= 1e-6 or capacity - total <= 1e-6
            ):
                status = "converged"
                break

            if total > capacity:
                low = (price, demands)
            else:
                high = (price, demands)

            # Raffinement lorsque la demande change brusquement
            if low is not None and high is not None:

                if high[0] - low[0] <= 0.0001:
                    over = sum(low[1].values())
                    under = sum(high[1].values())
                    weight = (capacity - under) / (over - under)

                    allocations = {
                        i: weight * low[1][i]
                           + (1 - weight) * high[1][i]
                        for i in ship.reefer_ids
                    }

                    status = "interpolated"
                    break

                ship.lambda_price = (low[0] + high[0]) / 2

            else:
                ship.update_price(self.eta)

        # Garantir une allocation physiquement admissible
        allocations = {
            i: allocations.get(i, 0)
            for i in ship.reefer_ids
        }

        total = sum(allocations.values())

        if total > capacity and total > 0:
            allocations = {
                i: p * capacity / total
                for i, p in allocations.items()
            }

        self.last_allocations = allocations.copy()

        return {
            "allocations": allocations,
            "history": history,
            "status": status,
            "iterations": len(history),
            "lambda": ship.lambda_price
        }
