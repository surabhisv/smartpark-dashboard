from flask import Flask, render_template, jsonify
import threading
import time
import random

app = Flask(__name__)

# Global variable to store parking slot data
parking_data = {
    "slots": [
        {"id": 1, "status": "Free"},
        {"id": 2, "status": "Free"},
        {"id": 3, "status": "Free"},
        {"id": 4, "status": "Free"}
    ],
    "last_updated": time.strftime("%H:%M:%S"),
    "mode": "demo"  # Will change to "live" when hardware is connected
}

# ============================================
# DEMO MODE - Simulates random parking changes
# ============================================
def simulate_parking_data():
    """Simulates parking slot changes for testing the dashboard"""
    print("🚗 Running in DEMO MODE - Simulating parking data")
    print("📌 Dashboard ready at: http://localhost:5000")
    
    while True:
        # Randomly change slot status (10% chance per slot every 3 seconds)
        for slot in parking_data["slots"]:
            if random.random() < 0.10:  # 10% chance
                slot["status"] = "Occupied" if slot["status"] == "Free" else "Free"
        
        parking_data["last_updated"] = time.strftime("%H:%M:%S")
        time.sleep(3)  # Update every 3 seconds


# ============================================
# HARDWARE MODE - Ready for Arduino integration
# ============================================
def read_arduino_data():
    """
    This function will read real data from Arduino when hardware is ready.
    
    HARDWARE SETUP:
    1. Connect Arduino to Raspberry Pi via USB
    2. Uncomment the code below
    3. Update SERIAL_PORT to match your Arduino port
    4. Arduino should send data in format: "1,0,1,0" (1=Occupied, 0=Free)
    """
    
    # Uncomment below when hardware is ready:
    # -------------------------------------------
    # import serial
    # 
    # SERIAL_PORT = '/dev/ttyACM0'  # Change this to your Arduino port
    # BAUD_RATE = 9600
    # 
    # try:
    #     ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    #     time.sleep(2)  # Wait for connection
    #     parking_data["mode"] = "live"
    #     print("✅ Connected to Arduino!")
    #     
    #     while True:
    #         if ser.in_waiting > 0:
    #             line = ser.readline().decode('utf-8').strip()
    #             # Expected format: "1,0,1,0" (1=Occupied, 0=Free)
    #             if line and ',' in line:
    #                 slot_values = line.split(',')
    #                 if len(slot_values) == 4:
    #                     for i, value in enumerate(slot_values):
    #                         parking_data["slots"][i]["status"] = "Occupied" if value.strip() == '1' else "Free"
    #                     parking_data["last_updated"] = time.strftime("%H:%M:%S")
    #         time.sleep(0.5)
    # 
    # except serial.SerialException as e:
    #     print(f"❌ Serial connection error: {e}")
    #     print("🔄 Falling back to demo mode...")
    #     simulate_parking_data()
    # -------------------------------------------
    
    # For now, just run demo mode
    simulate_parking_data()


@app.route('/')
def index():
    """Render the main dashboard page"""
    return render_template("index.html")


@app.route('/api/slots')
def get_slots():
    """API endpoint that returns current parking slot status"""
    total_slots = len(parking_data["slots"])
    occupied = sum(1 for slot in parking_data["slots"] if slot["status"] == "Occupied")
    free = total_slots - occupied
    
    return jsonify({
        "slots": parking_data["slots"],
        "summary": {
            "total": total_slots,
            "occupied": occupied,
            "free": free
        },
        "last_updated": parking_data["last_updated"],
        "mode": parking_data["mode"]
    })


if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚗 SmartPark Dashboard Starting...")
    print("="*50)
    
    # Start data simulation/reading thread
    data_thread = threading.Thread(target=read_arduino_data, daemon=True)
    data_thread.start()
    
    print("\n💡 DEMO MODE: Dashboard is simulating parking data")
    print("🔧 When hardware is ready, follow instructions in app.py")
    print("\n" + "="*50 + "\n")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)