from pathlib import Path
from rdflib import Graph, Namespace


class KnowledgeBase:

    def __init__(self):
        self.graph = Graph()
        self.graph.parse(Path(__file__).with_name("cargo.ttl"),
                         format="turtle")
        self.cargo = Namespace("https://example.org/sma/cargo#")

    def get_constraints(self, cargo_type):
        subject = self.cargo[cargo_type]

        values = [
            self.graph.value(subject, self.cargo[prop])
            for prop in ["tMin", "tMax", "weight"]
        ]

        if any(value is None for value in values):
            raise ValueError(f"Unknown cargo: {cargo_type}")

        return dict(zip(
            ["t_min", "t_max", "weight"],
            map(float, values)
        ))

    def thermal_status(self, cargo_type, temperature):
        constraints = self.get_constraints(cargo_type)

        if temperature > constraints["t_max"]:
            return "too_warm"

        if temperature < constraints["t_min"]:
            return "too_cold"

        return "normal"
