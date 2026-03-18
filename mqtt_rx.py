import paho.mqtt.client as mqtt
import json
import time
import threading
from config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC

devices = {}  
lock = threading.Lock()

def on_connect(client, userdata, flags, rc):
    print("MQTT Connected:", rc)
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())

        mac = data["mac"]
        rssi = data["rssi"]
        now = time.time()

        with lock:
            devices.setdefault(mac, []).append((now, rssi))

    except Exception as e:
        print("MQTT Error:", e)

def on_disconnect(client, userdata, rc):
    print("Reconnecting MQTT...")
    while True:
        try:
            client.reconnect()
            break
        except:
            time.sleep(5)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_start()