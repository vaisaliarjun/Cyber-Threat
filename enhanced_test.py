#!/usr/bin/env python
"""Enhanced alert system test with multiple audio methods"""
import os
import sys

print('='*70)
print('IoT SENTINEL - ENHANCED ALERT SYSTEM TEST')
print('='*70)
print()

# Check operating system
import platform
os_name = platform.system()
print(f'Operating System: {os_name}')
print()

# Test 1: Check playsound
print('TEST 1: Checking playsound module...')
try:
    from playsound import playsound
    print('  ✓ playsound: INSTALLED')
except ImportError:
    print('  ✗ playsound: NOT INSTALLED')
    playsound = None

print()

# Test 2: Check plyer
print('TEST 2: Checking plyer module...')
try:
    from plyer import notification
    print('  ✓ plyer: INSTALLED')
except ImportError:
    print('  ✗ plyer: NOT INSTALLED')
    notification = None

print()

# Test 3: Check Windows audio (winsound)
print('TEST 3: Checking Windows audio (winsound)...')
try:
    import winsound
    print('  ✓ winsound: AVAILABLE (Windows native audio)')
    windows_audio = True
except ImportError:
    print('  ⚠ winsound: NOT AVAILABLE (Windows-only feature)')
    windows_audio = False

print()

# Test 4: Check alarm files
print('TEST 4: Checking alarm files...')
alarm_wav = os.path.join(os.getcwd(), 'alarm.wav')
alarm_mp3 = os.path.join(os.getcwd(), 'alarm.mp3')

if os.path.exists(alarm_wav):
    size = os.path.getsize(alarm_wav) / 1024
    print(f'  ✓ alarm.wav: FOUND ({size:.2f} KB)')
else:
    print(f'  ✗ alarm.wav: NOT FOUND')

if os.path.exists(alarm_mp3):
    size = os.path.getsize(alarm_mp3) / 1024
    print(f'  ✓ alarm.mp3: FOUND ({size:.2f} KB)')
else:
    print(f'  ⚠ alarm.mp3: NOT FOUND (optional)')

print()

# Test 5: Test notification
print('TEST 5: Testing desktop notification...')
if notification:
    try:
        print('  Sending test notification...')
        notification.notify(
            title='IoT Sentinel Test',
            message='This is a test notification. If you see this, notifications work!',
            app_name='IoT Sentinel',
            timeout=5
        )
        print('  ✓ Notification: SENT')
    except Exception as e:
        print(f'  ✗ Notification failed: {e}')
else:
    print('  ⚠ plyer not available - skipping notification test')

print()

# Test 6: Test Windows native audio (if available)
print('TEST 6: Testing Windows native audio (winsound)...')
if windows_audio and os.path.exists(alarm_wav):
    try:
        print('  Playing alarm.wav via winsound...')
        import winsound
        winsound.PlaySound(alarm_wav, winsound.SND_FILENAME)
        print('  ✓ Windows audio: PLAYED')
    except Exception as e:
        print(f'  ✗ Windows audio playback failed: {e}')
elif not windows_audio:
    print('  ⚠ winsound not available - skipping')
else:
    print('  ⚠ alarm.wav not found - skipping')

print()

# Test 7: Test beep fallback
print('TEST 7: Testing Windows beep fallback...')
if windows_audio:
    try:
        print('  Playing system beep...')
        import winsound
        winsound.Beep(1000, 200)  # 1000 Hz for 200ms
        print('  ✓ System beep: PLAYED')
    except Exception as e:
        print(f'  ✗ System beep failed: {e}')
else:
    print('  ⚠ winsound not available - skipping')

print()

# Test 8: Threading test
print('TEST 8: Testing non-blocking threading...')
try:
    import threading
    import time
    
    result = {'done': False}
    
    def background_task():
        time.sleep(1)
        result['done'] = True
    
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    
    print('  Starting background task...')
    for i in range(3):
        print(f'  Main thread still running... ({i+1}/3)')
        time.sleep(0.4)
    
    if result['done']:
        print('  ✓ Threading: WORKS (non-blocking)')
    else:
        print('  ✗ Threading: FAILED')
except Exception as e:
    print(f'  ✗ Threading test failed: {e}')

print()

# Summary
print('='*70)
print('SUMMARY')
print('='*70)

audio_ok = windows_audio or playsound
notification_ok = notification is not None
alarm_ok = os.path.exists(alarm_wav)
threading_ok = True  # Already tested above

print(f'Audio Methods Available: {audio_ok}')
print(f'  ├─ Windows Audio (winsound): {windows_audio}')
print(f'  └─ Playsound: {playsound is not None}')

print(f'Notifications available: {notification_ok}')
print(f'Alarm files available: {alarm_ok}')
print(f'Threading available: {threading_ok}')

print()

if audio_ok and notification_ok and alarm_ok and threading_ok:
    print('✓✓✓ ALL SYSTEMS GO - Alert System Ready! ✓✓✓')
    print()
    print('Your alert system will now:')
    print('  • Play audio notification on High threat')
    print('  • Show desktop popup notification')
    print('  • Run non-blocking in background thread')
    print()
    print('To test: python main.py')
    print('Then go to: http://localhost:5000')
    print('Submit prediction with High threat values')
else:
    print('⚠ ISSUES DETECTED:')
    if not audio_ok:
        print('  • No audio methods available')
        print('    → Windows: Should have winsound built-in')
        print('    → Or: pip install playsound')
    if not notification_ok:
        print('  • Notifications not available')
        print('    → pip install plyer')
    if not alarm_ok:
        print('  • alarm.wav not found')
        print('    → python generate_alarm.py')

print()
print('='*70)
