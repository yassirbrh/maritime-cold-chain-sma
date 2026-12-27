from time import monotonic
from models.devices import Sensor, Actuator


def build_devices(reefers, connect):
    devices = []

    for r in reefers:
        i = int(r.prefix.split("/")[-1])

        sensor = Sensor(i, connect(f"sensor_{i}"))

        actuator = Actuator(
            i, connect(f"actuator_{i}"),
            r.temperature, r.external_temperature, r.max_power
        )

        devices.append((sensor, actuator))

    return devices


def wait_for(reefer, condition):
    deadline = monotonic() + 5

    while not condition():
        if monotonic() >= deadline:
            raise TimeoutError("Missing IoT message")

        reefer.step()


def measure_all(reefers, devices, tick):
    for r, (sensor, actuator) in zip(reefers, devices):
        sensor.publish_temperature(actuator.temperature, tick)

        wait_for(r, lambda: r.last_measurement == tick)


def apply_allocations(ship, reefers, devices, allocations, tick):
    ship.send_allocations(allocations, tick)

    for r, (sensor, actuator) in zip(reefers, devices):
        wait_for(r, lambda: r.last_command == tick)

        if not actuator.step():
            raise RuntimeError("Actuator command failed")

        wait_for(r, lambda: r.last_feedback == tick)
