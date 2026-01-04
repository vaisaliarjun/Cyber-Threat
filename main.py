from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
import pickle

# Requirements:
# flask
# flask-cors
# pandas
# openpyxl
# scikit-learn
# tensorflow
# numpy

app = Flask(__name__)
CORS(app)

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
    if not os.path.exists(MODEL_PATH):
        print("Training model...")
        model, scaler, le_protocol, le_target = train_model()
    else:
        from tensorflow.keras.models import load_model
        model = load_model(MODEL_PATH)
        with open(SCALER_PATH, 'rb') as f:
            scaler = pickle.load(f)
        with open(ENCODER_PATH, 'rb') as f:
            artifacts = pickle.load(f)
            le_protocol = artifacts['protocol']
            le_target = artifacts['target']

load_resources()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dataset')
def dataset_page():
    df = pd.read_excel(DATASET_PATH)
    data = df.head(50).to_dict(orient='records')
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
        
        return jsonify({
            'threat_level': threat_level,
            'confidence': f"{confidence*100:.2f}%",
            'probabilities': probs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
