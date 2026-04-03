## IoT Sentinel - Alarm & Notification System Setup

### 🚀 Quick Start

#### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 2: Generate or Add Alarm Sound

Option A - Generate alarm automatically:
```bash
python generate_alarm.py
```
This will create an `alarm.mp3` file in the project folder.

Option B - Use your own alarm sound:
- Download an alarm sound (e.g., from https://freesound.org/search/?q=alarm)
- Save it as `alarm.mp3` in the project folder

#### Step 3: Run the Application

```bash
python main.py
```

The Flask server will start on `http://localhost:5000`

---

### 📋 Features

✅ **Desktop Notifications** - Shows "IoT Security Alert" when high threat detected
✅ **Alarm Sound** - Plays `alarm.mp3` automatically
✅ **Non-Blocking** - Uses threading to prevent program freezing
✅ **Error Handling** - Gracefully handles missing files or modules
✅ **Modular Design** - Easy to customize alert messages

---

### 🔧 How It Works

#### Alert Trigger
When the model predicts a **"High"** threat level:
1. `trigger_alert()` function is called
2. Desktop notification appears with threat details
3. Alarm sound plays in background (via threading)
4. Program continues running without freeze

#### Code Location
- **Alert System**: `main.py` (lines 15-50)
- **Trigger Point**: `predict()` route (when threat_level == "High")

---

### 📝 Customization

#### Change Alert Message
Edit the message in `main.py`, line 117:

```python
trigger_alert(f"Custom message: {threat_level}")
```

#### Use Different Alarm Sound
1. Rename your alarm file to match the path in `main.py`:
   ```python
   ALARM_PATH = os.path.join(os.path.dirname(__file__), 'your_alarm.mp3')
   ```

#### Disable Notifications/Alarms
If modules not installed, the system gracefully skips them:
- No plyer? → Notification skipped (but logged in console)
- No playsound? → Alarm skipped (but logged in console)
- Missing alarm.mp3? → Skipped with warning message

---

### 🐛 Troubleshooting

#### Issue: "Plyer not installed" warning
```bash
pip install plyer
```

#### Issue: "Playsound not installed" warning
```bash
pip install playsound
```

#### Issue: Alarm doesn't play on Linux
You may need:
```bash
sudo apt-get install ffmpeg libavformat-dev libavcodec-dev
pip install pydub
```

#### Issue: Desktop notification not appearing (Windows)
- Check if notifications are enabled in Windows Settings
- Run Python as Administrator
- Plyer works best on Windows 10+

#### Issue: Module import errors
Reinstall all dependencies:
```bash
pip install --upgrade -r requirements.txt
```

---

### 📂 Project Structure

```
IoT-Sentinel/
├── main.py                    # Flask app + Alert system
├── generate_alarm.py          # Generate alarm sound
├── alarm.mp3                  # Alarm sound file (generated)
├── requirements.txt           # Python dependencies
├── model.keras               # Trained ML model
├── scaler.pkl                # Feature scaler
├── encoder.pkl               # Label encoder
├── static/
│   ├── css/style.css
│   └── js/script.js
└── templates/
    ├── index.html
    ├── dataset.html
    └── about.html
```

---

### 🎯 Testing the Alert System

1. Start the application: `python main.py`
2. Go to `http://localhost:5000`
3. Input values that trigger "High" threat:
   - High packet size
   - High failed login attempts
   - Unusual traffic detected
4. Submit prediction → Alert should trigger!

---

### 📚 API Endpoints

**POST /predict**
- Accepts: JSON with network features
- Returns: Threat level + confidence + probabilities
- Side Effect: Triggers alert if threat is "High"

Expected Input:
```json
{
  "packet_size": 1024,
  "protocol": "TCP",
  "source_port": 8080,
  "destination_port": 443,
  "failed_login_attempts": 5,
  "data_transfer_rate_kbps": 512,
  "malware_signature_detected": 1,
  "unusual_traffic": 1
}
```

---

### ⚙️ System Requirements

- Python 3.8+
- Windows / macOS / Linux
- ~500MB disk space (for TensorFlow)
- Speaker/Audio output (for alarm sound)

---

### 📞 Support

For issues:
1. Check console output for error messages
2. Verify all dependencies installed: `pip list`
3. Regenerate alarm sound: `python generate_alarm.py`
4. Check file permissions in project folder

---

**Note**: This alert system is non-blocking and thread-safe. Multiple alerts can queue without freezing the Flask app.
