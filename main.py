from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
import threading
import time
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
import pickle

# Notification and Alarm Imports
try:
    from playsound import playsound
except ImportError:
    playsound = None

try:
    from plyer import notification
except ImportError:
    notification = None

# Windows audio fallback
try:
    import winsound
    windows_audio = True
except ImportError:
    windows_audio = False

# Requirements:
# flask
# flask-cors
# pandas
# openpyxl
# scikit-learn
# tensorflow
# numpy
# playsound      <- Audio playback
# plyer          <- Desktop notifications
# 
# Note: winsound (Windows audio) is built-in on Windows
# Note: time module is built-in Python

app = Flask(__name__)
CORS(app)

# =====================================================
# ALERT AND NOTIFICATION SYSTEM
# =====================================================
# Try to find alarm file (supports both .mp3 and .wav)
ALARM_MP3 = os.path.join(os.path.dirname(__file__), 'alarm.mp3')
ALARM_WAV = os.path.join(os.path.dirname(__file__), 'alarm.wav')
ALARM_PATH = ALARM_MP3 if os.path.exists(ALARM_MP3) else ALARM_WAV

def trigger_alert(message="High Traffic Detected in Network!"):
    """
    Trigger desktop notification and play alarm sound in a separate thread.
    Prevents program freezing by running in background thread.
    
    Args:
        message (str): Custom message for the notification
    """
    def alert_thread():
        try:
            # Desktop Notification
            if notification:
                notification.notify(
                    title='IoT Security Alert',
                    message=message,
                    app_name='IoT Sentinel',
                    timeout=10
                )
            else:
                print("[WARNING] Plyer not installed. Skipping desktop notification.")
                print(f"[ALERT] {message}")
        except Exception as e:
            print(f"[ERROR] Notification failed: {str(e)}")
        
        try:
            # Play Alarm Sound - Try multiple methods
            alarm_played = False
            
            # Method 1: Windows native audio (most reliable on Windows)
            if windows_audio and os.path.exists(ALARM_PATH):
                try:
                    print(f"[AUDIO] Playing alarm via Windows: {ALARM_PATH}")
                    winsound.PlaySound(ALARM_PATH, winsound.SND_FILENAME)
                    alarm_played = True
                    print("[AUDIO] Alarm played successfully!")
                except Exception as e:
                    print(f"[WARNING] Windows audio failed: {e}")
            
            # Method 2: Playsound fallback
            if not alarm_played and playsound and os.path.exists(ALARM_PATH):
                try:
                    print(f"[AUDIO] Playing alarm via playsound: {ALARM_PATH}")
                    playsound(ALARM_PATH)
                    alarm_played = True
                    print("[AUDIO] Alarm played successfully!")
                except Exception as e:
                    print(f"[WARNING] Playsound failed: {e}")
            
            # Method 3: Windows beep fallback
            if not alarm_played and windows_audio:
                try:
                    print("[AUDIO] Windows beep fallback activated")
                    for i in range(4):
                        winsound.Beep(1000, 500)  # 1000 Hz for 500ms
                        if i < 3:
                            import time
                            time.sleep(200/1000)
                    alarm_played = True
                    print("[AUDIO] Beep alarm played successfully!")
                except Exception as e:
                    print(f"[WARNING] Windows beep failed: {e}")
            
            if not alarm_played:
                if not os.path.exists(ALARM_PATH):
                    print("[WARNING] No alarm file found (alarm.mp3 or alarm.wav).")
                    print("          Run 'python generate_alarm.py' to create one.")
                if not playsound and not windows_audio:
                    print("[WARNING] No audio playback methods available.")
                
        except Exception as e:
            print(f"[ERROR] Alarm sound failed: {str(e)}")
    
    # Run alert in background thread to prevent freezing
    alert_thread_obj = threading.Thread(target=alert_thread, daemon=True)
    alert_thread_obj.start()

# =====================================================

DATASET_PATH = 'attached_assets/dataset_1767512921141.xlsx'
MODEL_PATH = 'model.keras'
SCALER_PATH = 'scaler.pkl'
ENCODER_PATH = 'encoder.pkl'

def train_model():
    df = pd.read_excel(DATASET_PATH)
    
    # Feature engineering
    le_protocol = LabelEncoder()
    df['protocol'] = le_protocol.fit_transform(df['protocol'])
    
    X = df.drop('threat_level', axis=1)
    y = df['threat_level']
    
    le_target = LabelEncoder()
    y_encoded = le_target.fit_transform(y)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Deep Learning Model
    model = Sequential([
        Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
        Dropout(0.3),
        Dense(64, activation='relu'),
        Dropout(0.2),
        Dense(32, activation='relu'),
        Dense(len(le_target.classes_), activation='softmax')
    ])
    
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    model.fit(X_train, y_train, epochs=30, batch_size=32, verbose=0)
    
    # Save artifacts
    model.save(MODEL_PATH)
    with open(SCALER_PATH, 'wb') as f:
        pickle.dump(scaler, f)
    with open(ENCODER_PATH, 'wb') as f:
        pickle.dump({'protocol': le_protocol, 'target': le_target}, f)
    
    return model, scaler, le_protocol, le_target

# Global variables for model
model = None
scaler = None
le_protocol = None
le_target = None

def load_resources():
    global model, scaler, le_protocol, le_target
    # Always retrain if we want the new data to be active
    print("Training model with updated dataset...")
    model, scaler, le_protocol, le_target = train_model()

load_resources()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dataset')
def dataset_page():
    df = pd.read_excel(DATASET_PATH)
    data = df.to_dict(orient='records')
    return render_template('dataset.html', data=data)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        # Input features
        features = [
            float(data['packet_size']),
            le_protocol.transform([data['protocol']])[0],
            float(data['source_port']),
            float(data['destination_port']),
            float(data['failed_login_attempts']),
            float(data['data_transfer_rate_kbps']),
            int(data['malware_signature_detected']),
            int(data['unusual_traffic'])
        ]
        
        features_scaled = scaler.transform([features])
        prediction = model.predict(features_scaled, verbose=0)
        class_idx = np.argmax(prediction)
        threat_level = le_target.inverse_transform([class_idx])[0]
        confidence = float(np.max(prediction))
        
        # Format probabilities for the graph
        probs = {le_target.classes_[i]: float(prediction[0][i]) for i in range(len(le_target.classes_))}
        
        # =====================================================
        # TRIGGER ALERT IF HIGH THREAT DETECTED
        # =====================================================
        if threat_level.lower() == "high":
            trigger_alert(f"High IoT Security Threat Detected!\nThreat Level: {threat_level}\nConfidence: {confidence*100:.2f}%")
        
        return jsonify({
            'threat_level': threat_level,
            'confidence': f"{confidence*100:.2f}%",
            'probabilities': probs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
