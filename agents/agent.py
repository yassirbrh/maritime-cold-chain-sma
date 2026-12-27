from abc import ABC, abstractmethod
from datetime import datetime, timezone


class Agent(ABC):

    def __init__(self, agent_id, mqtt_client):
        self.agent_id = agent_id
        self.mqtt_client = mqtt_client

    def send(self, topic, value, unit="", iteration=0):
        message = {
            "source": self.agent_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "iteration": iteration,
            "value": value,
            "unit": unit
        }

        self.mqtt_client.publish(topic, message)

    def receive(self, timeout=5):
        return self.mqtt_client.receive(timeout)

    @abstractmethod
    def step(self):
        pass
