from agents.agent import Agent


class GeneratorAgent(Agent):

    def __init__(self, generator_id, mqtt_client, max_power):
        super().__init__(f"generator_{generator_id}", mqtt_client)

        self.prefix = f"generator/{generator_id}"
        self.max_power = max_power
        self.available_power = max_power
        self.status = "operational"

    def fail(self):
        self.available_power = 0
        self.status = "failed"

    def restore(self):
        self.available_power = self.max_power
        self.status = "operational"

    def report_capacity(self, iteration=0):
        self.send(
            f"{self.prefix}/power",
            self.available_power,
            "kW",
            iteration
        )

    def step(self, iteration=0):
        self.report_capacity(iteration)
