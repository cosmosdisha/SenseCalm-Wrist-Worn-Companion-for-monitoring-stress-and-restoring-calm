import serial, joblib, numpy as np, tensorflow as tf, time
from scipy.signal import butter, filtfilt, find_peaks, medfilt

# --- 1. ASSETS & CONFIG ---
model = tf.keras.models.load_model('stress_lstm_model.h5')
scaler = joblib.load('hrv_scaler.pkl')

# Ensure the port matches your ESP32
ser = serial.Serial('/dev/cu.usbserial-0001', 115200, timeout=1)

FS = 64 
WINDOW_SAMPLES = 30 * FS 
SEQ_LEN = 10 

# Buffers
raw_ppg_buffer, feature_history, prediction_buffer = [], [], []
finger_detected = False
baseline_offset = 0.0  
last_vibration_time = 0 # Track the last time we triggered the motor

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

print("--- SYSTEM READY ---")
print("STEP 1: Place finger and stay PERFECTLY CALM for calibration...")

while True:
    line = ser.readline().decode('utf-8', errors='ignore').strip()
    if not line or "," not in line: continue
    
    try:
        ir_val, acc_val = map(float, line.split(','))
        
        if ir_val == 0:
            if finger_detected:
                print("\n[!] Disconnected. Resetting...")
                raw_ppg_buffer, feature_history, prediction_buffer = [], [], []
                finger_detected = False
            continue
        
        if not finger_detected:
            finger_detected = True

        raw_ppg_buffer.append(ir_val)
        movement_status = "STILL" if 8.5 < acc_val < 11.5 else "MOVING"

        if len(raw_ppg_buffer) >= WINDOW_SAMPLES:
            current_hrv = get_lab_grade_hrv(np.array(raw_ppg_buffer))
            
            if current_hrv:
                scaled_hrv = scaler.transform([current_hrv])[0]
                
                if len(feature_history) == 0:
                    input_data = np.array([[scaled_hrv] * SEQ_LEN])
                    initial_pred = model.predict(input_data, verbose=0)[0][0]
                    baseline_offset = initial_pred - 0.20 
                    print(f"\n[+] Calibration Complete. Offset: {baseline_offset:.2f}")
                
                feature_history.append(scaled_hrv)
                if len(feature_history) > SEQ_LEN: feature_history.pop(0)

                if len(feature_history) < SEQ_LEN:
                    print(f"| {movement_status} | Buffering: {(len(feature_history)/SEQ_LEN)*100:.0f}%", end='\r')
                else:
                    raw_pred = model.predict(np.array([feature_history]), verbose=0)[0][0]
                    
                    final_score = raw_pred - baseline_offset
                    final_score = np.clip(final_score, 0.0, 1.0) 
                    
                    prediction_buffer.append(final_score)
                    if len(prediction_buffer) > 10: prediction_buffer.pop(0)
                    
                    smoothed_score = np.mean(prediction_buffer)
                    state = "STRESS" if smoothed_score > 0.15 else "CALM"
                    
                    print(f"| {movement_status} | RESULT: {state} ({smoothed_score:.2f})")

                    # --- HAPTIC TRIGGER INTEGRATION ---
                    if state == "STRESS":
                        current_now = time.time()
                        # Only send 'S' if 12 seconds have passed (10s vibration + 2s rest)
                        if (current_now - last_vibration_time) > 12:
                            print(">>> TRIGGERING CALMING INTERVENTION (VIBRATION) <<<")
                            ser.write(b'S') 
                            last_vibration_time = current_now
            
            raw_ppg_buffer = raw_ppg_buffer[64:] 

    except Exception as e:
        # print(f"Error: {e}") # Uncomment to debug errors
        continue