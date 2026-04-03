#!/usr/bin/env python
"""Diagnostic test for alert system"""
import sys
import os

print('='*70)
print('IoT SENTINEL - AUDIO & NOTIFICATION DIAGNOSTIC TEST')
print('='*70)
print()

# Test 1: Check playsound
print('TEST 1: Checking playsound module...')
try:
    from playsound import playsound as ps_func
    print('  ✓ playsound: INSTALLED')
except ImportError as e:
    print(f'  ✗ playsound: NOT INSTALLED')
    print(f'    Error: {e}')
    ps_func = None

print()

# Test 2: Check plyer
print('TEST 2: Checking plyer module...')
try:
    from plyer import notification
    print('  ✓ plyer: INSTALLED')
except ImportError as e:
    print(f'  ✗ plyer: NOT INSTALLED')
    print(f'    Error: {e}')
    notification = None

print()

# Test 3: Check alarm files
print('TEST 3: Checking alarm files...')
current_dir = os.getcwd()
alarm_wav = os.path.join(current_dir, 'alarm.wav')
alarm_mp3 = os.path.join(current_dir, 'alarm.mp3')

if os.path.exists(alarm_wav):
    size = os.path.getsize(alarm_wav) / 1024
    print(f'  ✓ alarm.wav: FOUND ({size:.2f} KB)')
else:
    print(f'  ✗ alarm.wav: NOT FOUND')

if os.path.exists(alarm_mp3):
    size = os.path.getsize(alarm_mp3) / 1024
    print(f'  ✓ alarm.mp3: FOUND ({size:.2f} KB)')
else:
    print(f'  ✗ alarm.mp3: NOT FOUND')

print()

# Test 4: Test notification
print('TEST 4: Testing desktop notification...')
if notification:
    try:
        print('  Sending test notification...')
        notification.notify(
            title='IoT Sentinel Test',
            message='This is a test notification',
            app_name='IoT Sentinel',
            timeout=5
        )
        print('  ✓ Notification: SENT')
    except Exception as e:
        print(f'  ✗ Notification failed: {e}')
else:
    print('  ⚠ plyer not available - skipping notification test')

print()

# Test 5: Test audio playback
print('TEST 5: Testing audio playback...')
if ps_func and os.path.exists(alarm_wav):
    try:
        print('  Playing alarm.wav for 1 second...')
        ps_func(alarm_wav)
        print('  ✓ Audio: PLAYED')
    except Exception as e:
        print(f'  ✗ Audio playback failed: {e}')
elif not ps_func:
    print('  ⚠ playsound not available - skipping audio test')
else:
    print('  ⚠ alarm.wav not found - skipping audio test')

print()
print('='*70)
print('SUMMARY')
print('='*70)

if ps_func and notification and os.path.exists(alarm_wav):
    print('✓ ALL SYSTEMS OK - Alert system should work!')
else:
    print('⚠ ISSUES DETECTED:')
    if not ps_func:
        print('  • playsound not installed: pip install playsound')
    if not notification:
        print('  • plyer not installed: pip install plyer')
    if not os.path.exists(alarm_wav):
        print('  • alarm.wav missing: python generate_alarm.py')

print()
