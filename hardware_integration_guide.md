# 🔧 SmartPark Hardware Integration Guide

## Current Status
✅ **Dashboard is READY** - Running in demo mode with simulated data  
⏳ **Hardware Integration** - Follow this guide when Arduino setup is complete

---

## 📋 Prerequisites

### 1. Hardware Requirements
- ✅ Raspberry Pi (any model with USB ports)
- ✅ Arduino board (Uno/Mega/Nano)
- ✅ IR sensors (4x) connected to Arduino
- ✅ USB cable to connect Arduino to Raspberry Pi

### 2. Software Requirements
Install on Raspberry Pi:
```bash
pip install flask pyserial
```

---

## 🚀 Step-by-Step Integration

### Step 1: Arduino Code Setup

Your Arduino should send data in this **exact format**:
```
1,0,1,0
```

**Format Rules:**
- `1` = Slot is **Occupied**
- `0` = Slot is **Free**
- 4 values separated by commas (one per slot)
- Send via Serial at 9600 baud rate

**Example Arduino Code:**
```cpp
// Read 4 IR sensors and send status
void loop() {
  int slot1 = digitalRead(IR_SENSOR_1); // 1 or 0
  int slot2 = digitalRead(IR_SENSOR_2);
  int slot3 = digitalRead(IR_SENSOR_3);
  int slot4 = digitalRead(IR_SENSOR_4);
  
  // Send to Raspberry Pi
  Serial.print(slot1);
  Serial.print(",");
  Serial.print(slot2);
  Serial.print(",");
  Serial.print(slot3);
  Serial.print(",");
  Serial.println(slot4);
  
  delay(500); // Send every 500ms
}
```

---

### Step 2: Find Your Arduino Port

Connect Arduino to Raspberry Pi and run:
```bash
ls /dev/tty*
```

Look for ports like:
- `/dev/ttyACM0` (most common)
- `/dev/ttyUSB0`
- `/dev/ttyACM1`

Test the connection:
```bash
sudo chmod 666 /dev/ttyACM0  # Give permission
cat /dev/ttyACM0              # Should show data like: 1,0,1,0
```

---

### Step 3: Update app.py

Open `app.py` and locate the `read_arduino_data()` function (around line 38).

**UNCOMMENT these lines** (remove the `#` symbols):

```python
def read_arduino_data():
    # UNCOMMENT THIS ENTIRE SECTION:
    # -------------------------------------------
    import serial
    
    SERIAL_PORT = '/dev/ttyACM0'  # ⚠️ UPDATE THIS if needed
    BAUD_RATE = 9600
    
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Wait for connection
        parking_data["mode"] = "live"
        print("✅ Connected to Arduino!")
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                # Expected format: "1,0,1,0" (1=Occupied, 0=Free)
                if line and ',' in line:
                    slot_values = line.split(',')
                    if len(slot_values) == 4:
                        for i, value in enumerate(slot_values):
                            parking_data["slots"][i]["status"] = "Occupied" if value.strip() == '1' else "Free"
                        parking_data["last_updated"] = time.strftime("%H:%M:%S")
            time.sleep(0.5)
    
    except serial.SerialException as e:
        print(f"❌ Serial connection error: {e}")
        print("🔄 Falling back to demo mode...")
        simulate_parking_data()
    # -------------------------------------------
```

**THEN COMMENT OUT** the demo line at the bottom:
```python
    # For now, just run demo mode
    # simulate_parking_data()  # ⚠️ ADD # to disable demo mode
```

---

### Step 4: Update Serial Port (if needed)

If your Arduino is on a different port, change line 42:
```python
SERIAL_PORT = '/dev/ttyACM0'  # Change to your port (e.g., /dev/ttyUSB0)
```

---

### Step 5: Test & Run

1. **Stop the current Flask app** (Ctrl+C if running)

2. **Restart with hardware connection:**
```bash
python app.py
```

3. **Check terminal output:**
```
==================================================
🚗 SmartPark Dashboard Starting...
==================================================
✅ Connected to Arduino!
📌 Dashboard ready at: http://localhost:5000
==================================================
```

4. **Open dashboard:** `http://localhost:5000`

5. **Test sensors:** Block each IR sensor with your hand - the corresponding slot should turn RED (occupied) on the dashboard instantly!

---

## 🐛 Troubleshooting

### Problem: "Serial connection error"
**Solutions:**
- Check USB cable is connected
- Verify Arduino port: `ls /dev/tty*`
- Give permissions: `sudo chmod 666 /dev/ttyACM0`
- Check Arduino is sending data: `cat /dev/ttyACM0`

### Problem: Dashboard shows wrong status
**Solutions:**
- Verify Arduino sends format: `1,0,1,0`
- Check for extra spaces or characters
- Match baud rate (9600 on both Arduino and app.py)

### Problem: Permission denied on port
**Solution:**
```bash
sudo usermod -a -G dialout $USER
sudo reboot  # Logout and login
```

### Problem: Data not updating
**Solutions:**
- Check Arduino Serial.println() includes delay
- Verify dashboard is refreshing (watch timestamp)
- Check browser console for errors (F12)

---

## ✅ Verification Checklist

Before going live, verify:

- [ ] Arduino sends data in format: `1,0,1,0`
- [ ] Serial port is correct in app.py
- [ ] pyserial is installed: `pip list | grep pyserial`
- [ ] Hardware code is uncommented in app.py
- [ ] Demo mode line is commented out
- [ ] Terminal shows "✅ Connected to Arduino!"
- [ ] Dashboard shows "Connected & Live" status
- [ ] All 4 slots update when sensors are triggered
- [ ] Status changes appear within 1 second

---

## 🔄 Switching Between Demo and Live Mode

### To Enable Demo Mode (testing without hardware):
In `app.py`, around line 75:
```python
# Comment out simulate call, uncomment hardware
simulate_parking_data()
```

### To Enable Live Mode (with hardware):
In `app.py`, around line 75:
```python
# Uncomment hardware section, comment out simulate call
# simulate_parking_data()
```

---

## 📞 Quick Reference

| Component | Value |
|-----------|-------|
| Serial Port | `/dev/ttyACM0` or `/dev/ttyUSB0` |
| Baud Rate | `9600` |
| Data Format | `1,0,1,0` (comma-separated) |
| Update Rate | 500ms - 1000ms recommended |
| Dashboard URL | `http://localhost:5000` |
| API Endpoint | `http://localhost:5000/api/slots` |

---

## 🎯 Expected Behavior

**When working correctly:**
1. Terminal shows "✅ Connected to Arduino!"
2. Dashboard shows green "Connected & Live" status
3. Blocking IR sensor → Slot turns RED within 1 second
4. Unblocking sensor → Slot turns GREEN within 1 second
5. Summary counters update automatically
6. Timestamp updates in real-time

---

## 📝 Notes

- The app automatically falls back to demo mode if Arduino disconnects
- Dashboard refreshes every 1 second
- All 4 slots must send data (use `0` for unused slots)
- Keep Arduino Serial Monitor **CLOSED** when running Flask app
- Only one program can use the serial port at a time

---

## 🚀 You're Ready!

Once hardware is set up, these changes take **less than 2 minutes** to implement. The dashboard will seamlessly switch from demo to live mode!