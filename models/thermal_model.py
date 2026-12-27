class ThermalModel:

    def __init__(self, alpha=0.05, beta=0.5):
        self.alpha = alpha
        self.beta = beta

    def predict(self, temperature, external_temperature, power):
        return (
            temperature
            + self.alpha * (external_temperature - temperature)
            - self.beta * power
        )
