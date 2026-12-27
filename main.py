from communication.mqtt_client import MqttClient
from agents.cargo_kb_agent import CargoKBAgent
from agents.reefer_agent import ReeferAgent
from agents.generator_agent import GeneratorAgent
from agents.ship_energy_agent import ShipEnergyAgent
from models.consensus_algorithm import ConsensusAlgorithm
from simulation.io_cycle import (
    build_devices, measure_all, apply_allocations
)


def main():
    clients = []

    def connect(name):
        client = MqttClient(name)
        clients.append(client)
        return client

    try:
        kb = CargoKBAgent("cargo_kb", connect("cargo_kb"))

        generator = GeneratorAgent(
            1, connect("generator_1"), 5
        )

        ship = ShipEnergyAgent(
            "ship_energy", connect("ship_energy"), [1, 2]
        )

        reefers = [
            ReeferAgent(i, connect(f"reefer_{i}"),
                        "bananas", 16, 26)
            for i in [1, 2]
        ]

        devices = build_devices(reefers, connect)

        # 1. Récupération des connaissances
        for reefer in reefers:
            reefer.request_knowledge()
            kb.step()
            reefer.step()

        measure_all(reefers, devices, 0)

        # 2. Annonce de la puissance disponible
        generator.step()
        ship.step()

        print("Available power:", ship.total_power, "kW")

        # 3. Négociation énergétique
        consensus = ConsensusAlgorithm()
        result = consensus.solve(ship, reefers)

        allocations = result["allocations"]

        print("Status:", result["status"])
        print("Iterations:", result["iterations"])
        print("Lambda:", result["lambda"])
        print("Allocations:", allocations)
        print("Total power:", sum(allocations.values()), "kW")

        # 4. Application des décisions
        apply_allocations(ship, reefers, devices, allocations, 0)

        for reefer in reefers:
            print(
                reefer.agent_id,
                "| Power:", round(reefer.power, 2), "kW",
                "| Temperature:", round(reefer.temperature, 2), "C"
            )

        # 5. Réception des confirmations
        for _ in reefers:
            ship.step()

        assert len(ship.feedback) == len(reefers)
        assert sum(r.power for r in reefers) <= ship.total_power + 1e-8

        print("SYSTEM TEST PASSED")

    finally:
        for client in clients:
            client.close()


if __name__ == "__main__":
    main()
