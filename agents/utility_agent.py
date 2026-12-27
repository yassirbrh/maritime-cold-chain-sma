from agents.agent import Agent


class UtilityAgent(Agent):

    def __init__(self, agent_id, mqtt_client, utility_function):
        super().__init__(agent_id, mqtt_client)
        self.utility_function = utility_function

    def evaluate_utility(self, temperature, external_temperature, power):
        return self.utility_function.calculate(
            temperature, external_temperature, power
        )

    def select_best_action(self, temperature, external_temperature,
                           max_power, scarcity_price=0):

        utility = self.utility_function
        model = utility.thermal_model

        candidates = [0.0, max_power]

        t_natural = model.predict(temperature, external_temperature, 0)

        if model.beta > 0:
            for target in [utility.t_min, utility.t_max]:
                power = (t_natural - target) / model.beta
                candidates.append(max(0, min(max_power, power)))

        return max(
            candidates,
            key=lambda p: (
                self.evaluate_utility(
                    temperature, external_temperature, p
                ) - scarcity_price * p,
                -p
            )
        )
