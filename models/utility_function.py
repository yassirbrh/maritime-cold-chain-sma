class UtilityFunction:

    def __init__(self, thermal_model, t_min, t_max, weight, cost=2):
        self.thermal_model = thermal_model
        self.t_min = t_min
        self.t_max = t_max
        self.weight = weight
        self.cost = cost

    def thermal_violation(self, temperature):
        return max(
            0,
            temperature - self.t_max,
            self.t_min - temperature
        )

    def calculate(self, temperature, external_temperature, power):
        predicted = self.thermal_model.predict(
            temperature, external_temperature, power
        )

        penalty = self.weight * self.thermal_violation(predicted)

        return 100 - penalty - self.cost * power
