class Body:
    """Represents a physical body that can absorb or release heat."""

    def __init__(self, mass: float, heat_capacity: float, temperature: float):
        if mass <= 0:
            raise ValueError("Mass must be greater than 0.")
        if heat_capacity <= 0:
            raise ValueError("Heat capacity must be greater than 0.")
        if temperature < 0:
            raise ValueError("Temperature must be 0 or higher.")

        self.mass = mass
        self.heat_capacity = heat_capacity
        self.temperature = temperature

    def add_heat(self, delta_q: float) -> float:
        """Add heat (in Joules) to the body and return the updated temperature."""
        delta_t = delta_q / (self.mass * self.heat_capacity)
        self.temperature += delta_t
        return self.temperature


if __name__ == "__main__":
    test_body = Body(mass=100, heat_capacity=0.15, temperature=200)
    print(test_body.add_heat(20))
    print(test_body.add_heat(-40))