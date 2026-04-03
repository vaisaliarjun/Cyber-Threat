"""
Generate a simple alarm sound (alarm.mp3)
This script creates a basic alarm sound file that will be played when high threats are detected.

Install required dependency:
    pip install pydub

Note: You also need ffmpeg installed on your system:
    - Windows: choco install ffmpeg (or download from ffmpeg.org)
    - macOS: brew install ffmpeg
    - Linux: sudo apt-get install ffmpeg
"""

import os

def generate_alarm():
    """Generate a simple alarm sound using pydub"""
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        import math
        
        print("Generating alarm sound...")
        
        # Create a beeping alarm pattern (1000 Hz tone)
        frequency = 1000  # Hz
        duration = 500    # milliseconds per beep
        num_beeps = 4
        silence_duration = 200  # milliseconds
        
        # Generate sine wave
        beep = Sine(frequency).to_audio_segment(duration=duration)
        silence = AudioSegment.silent(duration=silence_duration)
        
        # Create alarm pattern
        alarm = AudioSegment.empty()
        for i in range(num_beeps):
            alarm += beep
            if i < num_beeps - 1:
                alarm += silence
        
        # Repeat pattern 2 times for longer alarm
        alarm = alarm * 2
        
        # Export as MP3
        output_path = os.path.join(os.path.dirname(__file__), 'alarm.mp3')
        alarm.export(output_path, format="mp3", bitrate="192k")
        
        print(f"✓ Alarm sound generated successfully: {output_path}")
        print(f"  File size: {os.path.getsize(output_path) / 1024:.2f} KB")
        
    except ImportError:
        print("[ERROR] pydub not installed!")
        print("\nTo install required packages:")
        print("  pip install pydub")
        print("\nYou also need ffmpeg:")
        print("  Windows: Download from https://ffmpeg.org/download.html")
        print("  macOS:   brew install ffmpeg")
        print("  Linux:   sudo apt-get install ffmpeg")
        
    except Exception as e:
        print(f"[ERROR] Failed to generate alarm: {str(e)}")

def create_simple_alarm():
    """
    Alternative: Create a simple beep-based alarm without pydub.
    Uses system beep on Windows.
    """
    try:
        import wave
        import struct
        
        print("Generating simple alarm sound using wave module...")
        
        # Audio parameters
        sample_rate = 44100  # Hz
        duration = 2  # seconds
        frequency = 1000  # Hz (pitch)
        volume = 0.5  # 0-1
        
        # Generate audio data
        num_samples = int(sample_rate * duration)
        frames = []
        
        for i in range(num_samples):
            # Create sine wave
            sample = int(32767.0 * volume * 0.5 * (1 + math.sin(2.0 * math.pi * frequency * i / sample_rate)))
            frames.append(struct.pack('<h', sample))
        
        # Create WAV file
        wav_path = os.path.join(os.path.dirname(__file__), 'alarm.wav')
        with wave.open(wav_path, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 2 bytes per sample
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b''.join(frames))
        
        print(f"✓ Alarm sound generated: {wav_path}")
        print("  Note: Update ALARM_PATH in main.py to 'alarm.wav' if not using MP3")
        
    except Exception as e:
        print(f"[ERROR] Failed to create alarm: {str(e)}")

if __name__ == '__main__':
    import math
    
    print("=" * 60)
    print("IoT Sentinel - Alarm Sound Generator")
    print("=" * 60)
    print("\nOptions:")
    print("1. Generate MP3 alarm (requires pydub + ffmpeg)")
    print("2. Generate simple WAV alarm (no extra dependencies)")
    print("\nNote: If you already have an alarm.mp3, you can skip this.")
    print("\nFor quick testing, you can also download a free alarm sound:")
    print("  https://freesound.org/search/?q=alarm")
    print("  Save it as 'alarm.mp3' in the project folder")
    print("=" * 60)
    
    choice = input("\nEnter choice (1 or 2, or press Enter to auto-detect): ").strip()
    
    if choice == '2' or (choice == '' and os.name == 'nt'):
        create_simple_alarm()
    else:
        generate_alarm()
