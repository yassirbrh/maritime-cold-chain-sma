from agents.utility_agent import UtilityAgent
from models.thermal_model import ThermalModel
from models.utility_function import UtilityFunction


class ReeferAgent(UtilityAgent):

    def __init__(self, reefer_id, mqtt_client, cargo_type,
                 temperature, external_temperature, max_power=8):

        super().__init__(f"reefer_{reefer_id}", mqtt_client, None)

        self.prefix = f"reefer/{reefer_id}"
        self.cargo_type = cargo_type
        self.temperature = temperature
        self.external_temperature = external_temperature
        self.max_power = max_power
        self.power = 0
        self.model = ThermalModel()
        self.last_command = -1
        self.last_measurement = -1
        self.last_feedback = -1

        self.kb_topic = f"cargo/kb/response/{self.agent_id}"

        for topic in [self.kb_topic, "ship/energy/lambda",
                      f"{self.prefix}/allocation",
                      f"{self.prefix}/temperature",
                      f"{self.prefix}/feedback"]:
            self.mqtt_client.subscribe(topic)

    def request_knowledge(self):
        self.send("cargo/kb/request", self.cargo_type)

    def calculate_demand(self, scarcity_price=0):
        return self.select_best_action(
            self.temperature,
            self.external_temperature,
            self.max_power,
            scarcity_price
        )

    def apply_power(self, power):
        self.power = max(0, min(self.max_power, power))
        self.temperature = self.model.predict(
            self.temperature, self.external_temperature, self.power
        )

    def step(self):
        received = self.receive()

        if received is None:
            return

        topic, message = received
        value = message["value"]
        iteration = message.get("iteration", 0)

        if topic == self.kb_topic:
            if "error" in value:
                raise ValueError(value["error"])

            self.utility_function = UtilityFunction(self.model, **value)

        elif topic == "ship/energy/lambda":
            demand = self.calculate_demand(value)
            self.send(f"{self.prefix}/demand", demand, "kW", iteration)


        elif topic == f"{self.prefix}/temperature":
            self.temperature = float(value)
            self.last_measurement = iteration

        elif topic == f"{self.prefix}/allocation":
            if iteration <= self.last_command:
                return

            self.send(
                f"{self.prefix}/command",
                value, "kW", iteration
            )

            self.last_command = iteration

        elif topic == f"{self.prefix}/feedback":
            if iteration <= self.last_feedback:
                return

            self.power = value["power_kw"]
            self.temperature = value["temperature_c"]
            self.last_feedback = iteration
