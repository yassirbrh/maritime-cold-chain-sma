import json
import queue
import threading
import paho.mqtt.client as mqtt


class MqttClient:

    def __init__(self, client_id, host="127.0.0.1", port=1883):
        self.messages = queue.Queue()
        self.connected = threading.Event()
        self.subscribed = threading.Event()

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=client_id
        )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_subscribe = self.on_subscribe

        self.client.will_set(
            f"agents/{client_id}/status",
            json.dumps({"source": client_id, "value": "offline"}),
            qos=1,
            retain=True
        )

        self.client.connect(host, port)
        self.client.loop_start()

        if not self.connected.wait(5):
            self.close()
            raise TimeoutError("Connexion MQTT échouée")

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            self.connected.set()

    def on_subscribe(self, client, userdata, mid, reason_codes, properties):
        if not any(code.is_failure for code in reason_codes):
            self.subscribed.set()

    def on_message(self, client, userdata, msg):
        try:
            self.messages.put((msg.topic, json.loads(msg.payload)))
        except (ValueError, UnicodeDecodeError):
            pass

    def subscribe(self, topic):
        self.subscribed.clear()
        self.client.subscribe(topic, qos=1)

        if not self.subscribed.wait(5):
            raise TimeoutError("Abonnement MQTT échoué")

    def publish(self, topic, message, retain=False):
        info = self.client.publish(
            topic, json.dumps(message), qos=1, retain=retain
        )
        info.wait_for_publish(timeout=5)

        if not info.is_published():
            raise TimeoutError("Publication MQTT échouée")

    def receive(self, timeout=5):
        try:
            return self.messages.get(timeout=timeout)
        except queue.Empty:
            return None

    def close(self):
        self.client.disconnect()
        self.client.loop_stop()
