from communication.message import Message
from models.thermal_model import ThermalModel


class Sensor:

    def __init__(self, reefer_id, mqtt_client):
        self.reefer_id = reefer_id
        self.mqtt = mqtt_client

    def publish_temperature(self, temperature, iteration):
        self.mqtt.publish(
            f"reefer/{self.reefer_id}/temperature",
            Message(
                f"sensor_{self.reefer_id}",
                temperature, "C", iteration
            ).to_dict()
        )


class Actuator:

    def __init__(self, reefer_id, mqtt_client,
                 temperature, external_temperature, max_power=8):

        self.reefer_id = reefer_id
        self.mqtt = mqtt_client
        self.temperature = temperature
        self.external_temperature = external_temperature
        self.max_power = max_power
        self.power = 0
        self.last_iteration = -1
        self.model = ThermalModel()

        self.prefix = f"reefer/{reefer_id}"
        self.mqtt.subscribe(f"{self.prefix}/command")

    def step(self):
        received = self.mqtt.receive()

        if received is None:
            return False

        topic, message = received
        iteration = message["iteration"]

        if iteration <= self.last_iteration:
            return False

        self.power = max(0, min(self.max_power, message["value"]))

        self.temperature = self.model.predict(
            self.temperature, self.external_temperature, self.power
        )

        self.last_iteration = iteration

        feedback = Message(
            f"actuator_{self.reefer_id}",
            {
                "power_kw": self.power,
                "temperature_c": self.temperature
            },
            iteration=iteration
        ).to_dict()

        self.mqtt.publish(f"{self.prefix}/feedback", feedback)
        self.mqtt.publish(f"{self.prefix}/state", feedback, retain=True)

        return True
