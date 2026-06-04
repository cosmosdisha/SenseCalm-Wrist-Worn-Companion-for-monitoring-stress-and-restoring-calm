from flask import Flask, jsonify, request
from flask_cors import CORS
import threading
import serial, joblib, numpy as np, tensorflow as tf, time
from scipy.signal import butter, filtfilt, find_peaks, medfilt

app = Flask(__name__)
CORS(app)

# --- 1. ASSETS & CONFIG ---
print("--- Starting App ---")
model = tf.keras.models.load_model('stress_lstm_model.h5')
print("--- Model Loaded ---")
scaler = joblib.load('hrv_scaler.pkl')
print("--- Scaler Loaded ---")

# Update port to match your ESP32 connection
try:
    ser = serial.Serial('/dev/cu.usbserial-0001', 115200, timeout=1)
    print("--- Serial Port Opened ---")
except Exception as e:
    print(f"Serial Error: {e}")

FS = 64 
WINDOW_SAMPLES = 30 * FS 
SEQ_LEN = 10 

# --- 2. GLOBAL STATE (The Bridge) ---
latest_data = {
    "state": "CALM",
    "score": 0.0,
    "ir_val": 0,
    "status": "STILL"
}

# --- 3. THE DSP PROCESSING ENGINE ---
def get_lab_grade_hrv(data):
    try:
        cleaned_data = medfilt(data, kernel_size=3)
        nyq = 0.5 * FS
        b, a = butter(3, [0.5 / nyq, 5.0 / nyq], btype="band")
        filtered = filtfilt(b, a, cleaned_data)
        
        windowed = filtered * np.hanning(len(filtered))
        peaks, _ = find_peaks(windowed, distance=FS * 0.4)
        if len(peaks) < 5: return None
        
        rr_intervals = np.diff(peaks) / FS
        valid_rr = rr_intervals[(rr_intervals > 0.4) & (rr_intervals < 1.5)]
        if len(valid_rr) < 3: return None
        
        return [np.mean(valid_rr), np.std(valid_rr), np.sqrt(np.mean(np.square(np.diff(valid_rr))))]
    except:
        return None

# --- 4. THE BACKGROUND SENSOR THREAD ---
def sensor_loop():
    global latest_data
    raw_ppg_buffer, feature_history, prediction_buffer = [], [], []
    finger_detected = False
    baseline_offset = 0.0  
    last_vibration_time = 0
    
    print("\n" + "="*40)
    print("🚀 SYSTEM STARTING: INITIALIZING HARDWARE...")
    print("="*40)
    print("\n👉 STEP 1: PLACE YOUR FINGER ON THE SENSOR NOW.")
    print("👉 STAY PERFECTLY STILL. DO NOT TALK OR MOVE.")
    print("="*40)

    while True:
        if ser.in_waiting > 500: # If there's too much old data...
            ser.reset_input_buffer() # ...trash it and get the newest heartbeat!
    
    
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if not line or "," not in line: continue
        
        try:
            ir_val, acc_val = map(float, line.split(','))
            latest_data["ir_val"] = ir_val 
            
            # Detect when the user finally puts their finger on
            if ir_val > 50000 and not finger_detected:
                finger_detected = True
                print("\n✅ FINGER DETECTED. STARTING CALIBRATION...")
                print("⏳ PLEASE WAIT 30 SECONDS...")

            if ir_val == 0:
                if finger_detected:
                    print("\n[!] DISCONNECTED. Please re-place finger.")
                    raw_ppg_buffer, feature_history, prediction_buffer = [], [], []
                    finger_detected = False
                continue

            if finger_detected:
                raw_ppg_buffer.append(ir_val)
                
                # Calibration Progress Bar (Visual Feedback)
                if len(raw_ppg_buffer) < WINDOW_SAMPLES:
                    progress = (len(raw_ppg_buffer) / WINDOW_SAMPLES) * 100
                    print(f"📡 Calibrating Baseline: [{('#' * int(progress//5)).ljust(20)}] {progress:.1f}%", end='\r')

                if len(raw_ppg_buffer) >= WINDOW_SAMPLES:
                    current_hrv = get_lab_grade_hrv(np.array(raw_ppg_buffer))
                    
                    if current_hrv:
                        scaled_hrv = scaler.transform([current_hrv])[0]
                        
                        # Set Baseline
                        if len(feature_history) == 0:
                            input_data = np.array([[scaled_hrv] * SEQ_LEN])
                            initial_pred = model.predict(input_data, verbose=0)[0][0]
                            baseline_offset = initial_pred - 0.20 
                            print("\n\n✨ CALIBRATION COMPLETE! ✨")
                            print("📈 SYSTEM LIVE: YOU CAN NOW OPEN INSIGHTS.HTML")
                            print("="*40 + "\n")
                        
                        feature_history.append(scaled_hrv)
                        if len(feature_history) > SEQ_LEN: feature_history.pop(0)

                        if len(feature_history) >= SEQ_LEN:
                            raw_pred = model.predict(np.array([feature_history]), verbose=0)[0][0]
                            final_score = np.clip(raw_pred - baseline_offset, 0.0, 1.0)
                            
                            prediction_buffer.append(final_score)
                            if len(prediction_buffer) > 10: prediction_buffer.pop(0)
                            
                            smoothed_score = np.mean(prediction_buffer)
                            state = "STRESS" if smoothed_score > 0.15 else "CALM"
                            
                            latest_data["state"] = state
                            latest_data["score"] = float(smoothed_score)
                            
                            # Log result to terminal so you can see it without the browser
                            print(f"| STATE: {state.ljust(6)} | SCORE: {smoothed_score:.2f} | IR: {int(ir_val)}", end='\r')

                            if state == "STRESS":
                                current_now = time.time()
                                if (current_now - last_vibration_time) > 12:
                                    ser.write(b'S') 
                                    last_vibration_time = current_now
                                    latest_data["status"] = "VIBRATING"
                            
                            elif state == "CALM":
                                if latest_data["status"] == "VIBRATING":
                                    ser.write(b'O') # Send the "Stop" command to Arduino
                                    latest_data["status"] = "STILL"
                                    print("\n✨ USER CALMED DOWN: STOPPING MOTOR")

                
                # Sliding window logic
                if len(raw_ppg_buffer) >= WINDOW_SAMPLES:
                    raw_ppg_buffer = raw_ppg_buffer[64:] 

        except Exception as e:
            continue

# --- 5. THE WEB INTERFACE (FLASK ROUTES) ---

@app.route('/get-status')
def get_status():
    return jsonify(latest_data)

@app.route('/trigger-haptic/<int:mode>')
def manual_haptic(mode):
    if mode == 0:
        ser.write(b'O') # Send 'O' for Stop
        return jsonify({"status": "Stopped"})
    elif 1 <= mode <= 6:
        ser.write(str(mode).encode())
        return jsonify({"status": "Haptic Triggered", "mode": mode})
    return jsonify({"status": "Invalid Mode"}), 400

if __name__ == '__main__':
    # Start sensor thread
    thread = threading.Thread(target=sensor_loop, daemon=True)
    thread.start()
    # Start web server
    app.run(host='0.0.0.0', port=5001)
