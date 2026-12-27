from agents.agent import Agent


class ShipEnergyAgent(Agent):

    def __init__(self, agent_id, mqtt_client, reefer_ids):
        super().__init__(agent_id, mqtt_client)

        self.reefer_ids = set(reefer_ids)
        self.capacities = {}
        self.demands = {}
        self.feedback = {}
        self.lambda_price = 0.0
        self.iteration = 0

        for topic in ["generator/+/power",
                      "reefer/+/demand",
                      "reefer/+/feedback"]:
            self.mqtt_client.subscribe(topic)

    @property
    def total_power(self):
        return sum(self.capacities.values())

    @property
    def total_demand(self):
        return sum(self.demands.values())

    def broadcast_price(self, iteration):
        self.iteration = iteration
        self.demands.clear()

        self.send("ship/energy/lambda",
                  self.lambda_price, iteration=iteration)

    def update_price(self, eta=0.1):
        deficit = self.total_demand - self.total_power

        self.lambda_price = max(
            0, self.lambda_price + eta * deficit
        )

        return self.lambda_price

    def send_allocations(self, allocations, iteration):
        if sum(allocations.values()) > self.total_power + 1e-8:
            raise ValueError("Power capacity exceeded")

        self.feedback.clear()

        for reefer_id, power in allocations.items():
            if reefer_id not in self.reefer_ids or power < 0:
                raise ValueError("Invalid allocation")

            self.send(f"reefer/{reefer_id}/allocation",
                      power, "kW", iteration)

    def step(self, timeout=5):
        received = self.receive(timeout)

        if received is None:
            return False

        topic, message = received
        value = message["value"]
        iteration = message.get("iteration", 0)

        _, agent_id, action = topic.split("/")
        agent_id = int(agent_id)

        if action == "power":
            self.capacities[agent_id] = value

        elif action == "demand" and iteration == self.iteration:
            if agent_id in self.reefer_ids:
                self.demands[agent_id] = value

        elif action == "feedback":
            self.feedback[agent_id] = value

        return True
