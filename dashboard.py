"""dashboard.py - Central monitoring dashboard"""
import paho.mqtt.client as mqtt
import threading, time
from datetime import datetime

GROUP_NUM = "0x4"  
TEMP_TOPIC = f"factory/group{GROUP_NUM}/+/temp"
ALERT_TOPIC = f"factory/group{GROUP_NUM}/alert"
CONTROL_TOPIC = f"factory/group{GROUP_NUM}/control"

sensor_data = {'A': {'temp': '--', 'status': 'unknown'},
               'B': {'temp': '--', 'status': 'unknown'}}

def on_connect(client, userdata, flags, rc):
    print("Dashboard connected")
    client.subscribe([(TEMP_TOPIC, 0), (ALERT_TOPIC, 1)])

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    now = datetime.now().strftime('%H:%M:%S')

    if '/temp' in topic:
        sensor_id = topic.split('/')[2].replace('sensor', '')
        sensor_data[sensor_id]['temp'] = payload
        sensor_data[sensor_id]['status'] = 'active'
        try:
            temp_val = float(payload)
            warning = " HIGH TEMP!" if temp_val > 28 else ""
            print(f"[{now}] Sensor {sensor_id}: {payload}C{warning}")
        except:
            print(f"[{now}] Sensor {sensor_id}: {payload}C")

    elif ALERT_TOPIC in topic:
        print(f"\n{'!'*50}")
        print(f"ALERT at {now}: {payload}")
        print(f"{'!'*50}\n")

def input_thread():
    while True:
        cmd = input("\nCommand (vent/status/exit): ").strip().lower()
        if cmd == "vent":
            client.publish(CONTROL_TOPIC, "VENT_OPEN", qos=1)
            print("  Vent command sent")
        elif cmd == "status":
            for sid in ['A', 'B']:
                print(f"Sensor {sid}: {sensor_data[sid]['status']}")
        elif cmd == "exit":
            client.disconnect()
            break


client = mqtt.Client(client_id=f"dashboard_group{GROUP_NUM}")
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883, 60)
client.loop_start()
threading.Thread(target=input_thread, daemon=True).start()

try:
    while True: time.sleep(1)
except KeyboardInterrupt:
    client.disconnect()