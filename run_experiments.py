import argparse
import random
from time import monotonic

from communication.mqtt_client import MqttClient
from agents.cargo_kb_agent import CargoKBAgent
from agents.reefer_agent import ReeferAgent
from agents.generator_agent import GeneratorAgent
from agents.ship_energy_agent import ShipEnergyAgent
from models.consensus_algorithm import ConsensusAlgorithm
from simulation.io_cycle import (
    build_devices, measure_all, apply_allocations
)
from models.strategies import (
    uncoordinated, nash, centralized_optimum
)
from models.metrics import (
    collect_metrics, evaluate_allocations,
    price_of_anarchy, save_csv
)


class LossyMqttClient(MqttClient):

    def __init__(self, client_id, loss_rate=0):
        super().__init__(client_id)
        self.loss_rate = loss_rate
        self.rng = random.Random(42)
        self.dropped = 0

    def receive(self, timeout=5):
        deadline = monotonic() + timeout

        while monotonic() < deadline:
            message = super().receive(
                max(0, deadline - monotonic())
            )

            if message is None:
                return None

            if (message[0].endswith("/demand")
                    and self.rng.random() < self.loss_rate):
                self.dropped += 1
                continue

            return message

        return None


def wait_until(ship, condition):
    deadline = monotonic() + 5

    while not condition():
        remaining = deadline - monotonic()

        if remaining <= 0:
            raise TimeoutError("Missing MQTT messages")

        ship.step(timeout=remaining)


def simulate(scenario, condition, steps):

    clients = []
    summaries, details, histories = [], [], []

    def connect(name, loss_rate=0):
        client = LossyMqttClient(name, loss_rate)
        clients.append(client)
        return client

    try:
        kb = CargoKBAgent("cargo_kb", connect("cargo_kb"))

        loss_rate = 0.1 if condition == "loss" else 0
        ship_client = connect("ship_energy", loss_rate)

        ship = ShipEnergyAgent(
            "ship_energy", ship_client, [1, 2, 3, 4]
        )

        capacities = (
            [6, 4] if condition in ["scarcity", "loss"]
            else [8, 8]
        )

        generators = [
            GeneratorAgent(i, connect(f"generator_{i}"), capacity)
            for i, capacity in enumerate(capacities, 1)
        ]

        cargo = [
            ("bananas", 15),
            ("apples", 4),
            ("frozen_meat", -18),
            ("frozen_fish", -18)
        ]

        reefers = [
            ReeferAgent(i, connect(f"reefer_{i}"), name, temp, 26)
            for i, (name, temp) in enumerate(cargo, 1)
        ]

        devices = build_devices(reefers, connect)

        for reefer in reefers:
            reefer.request_knowledge()
            kb.step()
            reefer.step()
            reefer.utility_function.cost = 1

        consensus = ConsensusAlgorithm()

        for tick in range(steps):

            if condition == "failure" and tick == steps // 2:
                generators[1].fail()

            ship.capacities.clear()

            for generator in generators:
                generator.step(tick)

            wait_until(ship, lambda: len(ship.capacities) == 2)
            capacity = ship.total_power
            measure_all(reefers, devices, tick)

            optimum = centralized_optimum(reefers, capacity)
            worst_nash = nash(reefers, capacity, worst=True)

            poa = price_of_anarchy(
                evaluate_allocations(reefers, optimum),
                evaluate_allocations(reefers, worst_nash)
            )

            iterations, price = 0, 0
            status = "baseline"

            if scenario == "S1":
                allocations = uncoordinated(reefers, capacity)

            elif scenario == "S2":
                allocations = nash(reefers, capacity)

            elif scenario == "S3":
                result = consensus.solve(ship, reefers)

                allocations = result["allocations"]
                iterations = result["iterations"]
                price = result["lambda"]
                status = result["status"]

                for row in result["history"]:
                    histories.append({
                        "condition": condition,
                        "step": tick,
                        **row
                    })

            else:
                allocations = optimum

            apply_allocations(
                ship, reefers, devices, allocations, tick
            )

            wait_until(ship, lambda: len(ship.feedback) == 4)

            assert sum(r.power for r in reefers) <= capacity + 1e-8

            summary, records = collect_metrics(reefers)

            metadata = {
                "scenario": scenario,
                "condition": condition,
                "step": tick
            }

            summaries.append({
                **metadata,
                **summary,
                "capacity": capacity,
                "poa": poa,
                "iterations": iterations,
                "lambda": price,
                "status": status,
                "dropped_messages": ship_client.dropped
            })

            for record in records:
                details.append({**metadata, **record})

            print(scenario, condition, "Step", tick,
                  "| Utility:", round(summary["global_utility"], 2))

        return summaries, details, histories

    finally:
        for client in clients:
            client.close()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=6)
    parser.add_argument("--condition", default="all")
    args = parser.parse_args()

    summaries, details, histories = [], [], []

    conditions = ["normal", "scarcity", "failure", "loss"]

    if args.condition != "all":
        conditions = [args.condition]

    for condition in conditions:

        scenarios = ["S3"] if condition == "loss" else [
            "S1", "S2", "S3", "S4"
        ]

        for scenario in scenarios:
            s, d, h = simulate(scenario, condition, args.steps)

            summaries.extend(s)
            details.extend(d)
            histories.extend(h)

            save_csv(summaries, "summary.csv")
            save_csv(details, "details.csv")
            save_csv(histories, "convergence.csv")

    print("EXPERIMENTS COMPLETED")
