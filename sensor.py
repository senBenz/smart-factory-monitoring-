"""
sensor.py - Factory temperature sensor with LWT
"""

import paho.mqtt.client as mqtt
import time, random, sys, platform, os

# ======== CONFIGURE THESE =========
GROUP_NUM = "0x4"      # CHANGE to your group number
SENSOR_ID = "B"       # First run: "A", Second run: "B"

TEMP_TOPIC = f"factory/group{GROUP_NUM}/sensor{SENSOR_ID}/temp"
ALERT_TOPIC = f"factory/group{GROUP_NUM}/alert"


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Sensor {SENSOR_ID}: Connected")
    else:
        print(f"Connection failed (code {rc})")
        sys.exit(1)


client_id = f"sensor_{SENSOR_ID}_group{GROUP_NUM}"
client = mqtt.Client(client_id=client_id)

# ===== CRITICAL: Last Will and Testament =====
client.will_set(
    topic=ALERT_TOPIC,
    payload=f"SENSOR_{SENSOR_ID}_FAILED",
    qos=1,          # QoS 1 ensures alert is delivered
    retain=True     # Keep last alert for new subscribers
)

client.on_connect = on_connect
client.connect("localhost", 1883, 60)
client.loop_start()

try:
    while True:
        temp = 20 + random.random() * 10
        client.publish(TEMP_TOPIC, f"{temp:.1f}", qos=0)
        print(f"[{time.strftime('%H:%M:%S')}] {SENSOR_ID}: {temp:.1f}C")
        time.sleep(3)

except KeyboardInterrupt:
    print(f"\nSensor {SENSOR_ID}: Normal shutdown")
    client.disconnect()