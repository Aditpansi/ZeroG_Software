#########################################################################################################
## FINAL — Modbus + Flask Integration for UI Dashboard
#########################################################################################################

import time
import threading
from flask import Flask, jsonify
from flask_cors import CORS
from pymodbus.client import ModbusSerialClient

# -------------------- CONFIG --------------------
PORT = "COM5"
BAUDRATE = 9600
DEVICE_IDS = [x for x in range(1,31)]   # all BS06 units on the same bus
POLL_INTERVAL = 0.05  # 50 ms
latest_values = {}    # shared dictionary: {device_id: value}
# ------------------------------------------------

app = Flask(__name__)
CORS(app)  # allow frontend to fetch from JS

# -------------------- MODBUS POLLING --------------------
def poll_modbus(client):
    """Background thread to continuously poll Modbus devices"""
    global latest_values
    print("Starting Modbus polling thread...")

    while True:
        for device_id in DEVICE_IDS:
            try:
                result = client.read_holding_registers(
                    address=0,
                    count=2,
                    device_id=device_id  # use correct kwarg for your pymodbus version
                )

                if result.isError():
                    print(f"Read error from device {device_id}: {result}")
                    latest_values[device_id] = None
                else:
                    raw = (result.registers[0] << 16) | result.registers[1]
                    if raw & 0x80000000:
                        raw -= 0x100000000
                    latest_values[device_id] = raw
                    print(f"Device {device_id} Weight: {raw} g")

            except Exception as e:
                print(f"Error reading device {device_id}: {e}")
                latest_values[device_id] = None

        time.sleep(POLL_INTERVAL)

# -------------------- FLASK ROUTE --------------------
@app.route("/api/loadcells", methods=["GET"])
def get_loadcell_data():
    """Return the latest readings as JSON"""
    return jsonify(latest_values)

# -------------------- MAIN --------------------
if __name__ == "__main__":
    client = ModbusSerialClient(
        port=PORT,
        baudrate=BAUDRATE,
        parity="N",
        stopbits=1,
        bytesize=8,
        timeout=0.3
    )

    if not client.connect():
        print(f"Failed to connect to BS06 bus on {PORT}")
        raise SystemExit

    print(f"Connected to BS06 bus on {PORT} @ {BAUDRATE} bps")

    # start background polling thread
    t = threading.Thread(target=poll_modbus, args=(client,), daemon=True)
    t.start()

    # start Flask API
    app.run(host="0.0.0.0", port=5000)
