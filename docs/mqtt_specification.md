# MQTT Communication Specification

Broker: Eclipse Mosquitto
Address: localhost:1883

## Topics

| Topic | Meaning | QoS | Retained |
|---|---|---|---|
| generator/{id}/power | Available generator power | 1 | No |
| reefer/{id}/temperature | Sensor measurement | 1 | No |
| cargo/kb/request | Cargo knowledge request | 1 | No |
| cargo/kb/response/{id} | Cargo constraints | 1 | No |
| ship/energy/lambda | Scarcity price | 1 | No |
| reefer/{id}/demand | Requested power | 1 | No |
| reefer/{id}/allocation | Validated allocation | 1 | No |
| reefer/{id}/command | Actuator command | 1 | No |
| reefer/{id}/feedback | Actuator feedback | 1 | No |
| reefer/{id}/state | Latest actuator state | 1 | Yes |
| agents/{id}/status | Last Will status | 1 | Yes |

## Wildcard subscriptions

- generator/+/power
- reefer/+/demand
- reefer/+/feedback
- reefer/# (optional monitoring)

## JSON message example

    {
        "source": "sensor_1",
        "timestamp": "2026-12-27T18:00:00Z",
        "iteration": 1,
        "value": 15.25,
        "unit": "C"
    }

## Reliability

QoS 1 provides at-least-once delivery.
Iteration identifiers help reject duplicate actuator commands.
Retained actuator states provide the latest known status.
LWT announces unexpected client disconnections.
The coordination algorithm uses a timeout and feasible fallback.

The current LWT payload contains source and offline status,
rather than the complete measurement envelope.

## Security

The prototype uses a local-only broker.
Authentication, TLS and topic-level ACLs are future improvements.
