import threading
import paho.mqtt.client as mqtt
import paho.mqtt.publish as publish

ready = threading.Event()
received = threading.Event()

def on_message(client, userdata, msg):
    print("ShipEnergyAgent a reçu :", msg.payload.decode())
    received.set()

subscriber = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

subscriber.on_message = on_message
subscriber.on_subscribe = lambda *args: ready.set()

subscriber.connect("127.0.0.1", 1883)
subscriber.subscribe("generator/1/power", qos=1)
subscriber.loop_start()

try:
    assert ready.wait(5), "Abonnement MQTT échoué"

    publish.single(
        "generator/1/power",
        payload="100 kW",
        qos=1,
        hostname="127.0.0.1"
    )

    assert received.wait(5), "Message non reçu"
finally:
    subscriber.disconnect()
    subscriber.loop_stop()
