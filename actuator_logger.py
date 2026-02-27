"""actuator_logger.py - Controls vent and logs all data"""
import paho.mqtt.client as mqtt
import time, os
from datetime import datetime

GROUP_NUM = "0x4"
ALL_TOPICS = f"factory/group{GROUP_NUM}/#"
CONTROL_TOPIC = f"factory/group{GROUP_NUM}/control"
VENT_STATUS_TOPIC = f"factory/group{GROUP_NUM}/vent/status"
LOG_FILE = f"factory_log_group{GROUP_NUM}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
vent_state = "UNKNOWN"

def on_connect(client, userdata, flags, rc):
    print("Logger/Actuator connected")
    client.subscribe(ALL_TOPICS)

def on_message(client, userdata, msg):
    global vent_state
    topic = msg.topic
    payload = msg.payload.decode()
    timestamp = datetime.now().strftime('%H:%M:%S')
    retained = "[RETAINED]" if msg.retain else ""

    with open(LOG_FILE, 'a') as f:
        f.write(f"{timestamp},{topic},{payload}\n")

    if '/temp' in topic:
        sensor = topic.split('/')[2]
        print(f"[{timestamp}] {sensor}: {payload}C")

    elif 'alert' in topic:
        print(f"\n{'!'*50}")
        print(f"ALERT {retained}: {payload}")
        with open(f"alerts_group{GROUP_NUM}.txt", 'a') as f:
            f.write(f"{timestamp}: {payload}\n")

    elif topic == CONTROL_TOPIC and payload == "VENT_OPEN":
        vent_state = "OPEN"
        print(f"ACTUATING VENT: OPEN at {timestamp} ***")
        client.publish(VENT_STATUS_TOPIC, "OPEN", qos=1, retain=True)
        with open(LOG_FILE, 'a') as f:
            f.write(f"{timestamp}: Vent status {{retained}}: {{payload}}\n")

    elif 'alert' in topic:
        print(f"\nALERT {retained}: {payload}")
        with open(f"alerts_group{GROUP_NUM}.txt", 'a') as f:
            f.write(f"{timestamp}: {payload}\n")


print(f"Logger started. Logging to: {LOG_FILE}")
client = mqtt.Client(client_id=f"logger_group{GROUP_NUM}")
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883, 60)
client.loop_start()

try:
    while True: time.sleep(1)
except KeyboardInterrupt:
    print(f"\nLogger stopped. Log saved to {LOG_FILE}")
    client.disconnect()