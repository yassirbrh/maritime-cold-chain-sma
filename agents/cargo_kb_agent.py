from agents.agent import Agent
from knowledge_base.kb import KnowledgeBase


class CargoKBAgent(Agent):

    def __init__(self, agent_id, mqtt_client):
        super().__init__(agent_id, mqtt_client)
        self.kb = KnowledgeBase()
        self.mqtt_client.subscribe("cargo/kb/request")

    def step(self):
        received = self.receive()

        if received is None:
            return

        topic, message = received

        if topic == "cargo/kb/request":
            cargo_type = message["value"]
            requester = message["source"]

            try:
                response = self.kb.get_constraints(cargo_type)
            except ValueError as error:
                response = {"error": str(error)}

            self.send(
                f"cargo/kb/response/{requester}",
                response,
                iteration=message.get("iteration", 0)
            )
