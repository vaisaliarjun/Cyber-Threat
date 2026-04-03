"""
Test Script for IoT Sentinel Alert System

This script tests the alarm and notification system without running the Flask web server.
Useful for verifying that playsound, plyer, and alarm.mp3 are working correctly.
"""

import os
import time
import threading
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test if required modules are installed"""
    print("=" * 60)
    print("Testing Imports...")
    print("=" * 60)
    
    modules = {
        'playsound': None,
        'plyer.notification': None,
    }
    
    # Test playsound
    try:
        from playsound import playsound as ps
        modules['playsound'] = ps
        print("✓ playsound: Installed")
    except ImportError:
        print("✗ playsound: NOT installed (pip install playsound)")
    
    # Test plyer
    try:
        from plyer import notification
        modules['plyer.notification'] = notification
        print("✓ plyer: Installed")
    except ImportError:
        print("✗ plyer: NOT installed (pip install plyer)")
    
    print()
    return modules

def test_alarm_file():
    """Check if alarm.mp3 exists"""
    print("=" * 60)
    print("Checking Alarm File...")
    print("=" * 60)
    
    alarm_path = os.path.join(os.path.dirname(__file__), 'alarm.mp3')
    
    if os.path.exists(alarm_path):
        size = os.path.getsize(alarm_path)
        print(f"✓ alarm.mp3: Found ({size / 1024:.2f} KB)")
        return True
    else:
        print(f"✗ alarm.mp3: NOT found at {alarm_path}")
        print("  Run: python generate_alarm.py")
        return False

def test_notification(notification_module):
    """Test desktop notification"""
    print("=" * 60)
    print("Testing Desktop Notification...")
    print("=" * 60)
    
    if not notification_module:
        print("⚠ plyer not installed, skipping notification test")
        return False
    
    try:
        notification_module.notify(
            title='IoT Sentinel Test',
            message='Alert System Test - If you see this, notifications work!',
            app_name='IoT Sentinel',
            timeout=5
        )
        print("✓ Notification sent!")
        time.sleep(2)
        return True
    except Exception as e:
        print(f"✗ Notification failed: {str(e)}")
        return False

def test_alarm_sound(playsound_module, alarm_exists):
    """Test alarm sound playback"""
    print("=" * 60)
    print("Testing Alarm Sound...")
    print("=" * 60)
    
    if not playsound_module:
        print("⚠ playsound not installed, skipping alarm test")
        return False
    
    if not alarm_exists:
        print("⚠ alarm.mp3 not found, skipping alarm test")
        return False
    
    alarm_path = os.path.join(os.path.dirname(__file__), 'alarm.mp3')
    
    def play_alarm():
        try:
            print("  Playing alarm sound...")
            playsound_module(alarm_path)
            print("✓ Alarm sound played successfully!")
        except Exception as e:
            print(f"✗ Alarm playback failed: {str(e)}")
    
    # Run in thread to prevent blocking
    alarm_thread = threading.Thread(target=play_alarm, daemon=True)
    alarm_thread.start()
    alarm_thread.join(timeout=5)
    
    return True

def test_threading():
    """Test threading implementation"""
    print("=" * 60)
    print("Testing Threading (Non-Blocking)...")
    print("=" * 60)
    
    result = {'done': False}
    
    def background_task():
        time.sleep(1)
        result['done'] = True
    
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    
    print("Starting background task...")
    for i in range(3):
        print(f"  Main thread still running... ({i+1}/3)")
        time.sleep(0.5)
    
    if result['done']:
        print("✓ Threading works - background task completed without blocking!")
        return True
    else:
        print("✗ Threading issue detected")
        return False

def test_full_alert_sequence(modules):
    """Test complete alert sequence"""
    print("=" * 60)
    print("Testing Full Alert Sequence...")
    print("=" * 60)
    
    playsound_module = modules['playsound']
    notification_module = modules['plyer.notification']
    alarm_exists = os.path.exists(
        os.path.join(os.path.dirname(__file__), 'alarm.mp3')
    )
    
    def trigger_test_alert():
        # Test notification
        if notification_module:
            try:
                notification_module.notify(
                    title='IoT Security Alert',
                    message='HIGH THREAT DETECTED: Test Alert',
                    app_name='IoT Sentinel',
                    timeout=10
                )
            except Exception as e:
                print(f"  Notification error: {str(e)}")
        
        # Test alarm
        if playsound_module and alarm_exists:
            try:
                alarm_path = os.path.join(os.path.dirname(__file__), 'alarm.mp3')
                playsound_module(alarm_path)
            except Exception as e:
                print(f"  Alarm error: {str(e)}")
    
    print("Triggering test alert in background thread...")
    alert_thread = threading.Thread(target=trigger_test_alert, daemon=True)
    alert_thread.start()
    
    print("✓ Alert triggered (notification + alarm running in background)")
    alert_thread.join(timeout=10)
    
    return True

def run_comprehensive_test():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " IoT Sentinel Alert System - Test Suite ".center(58) + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    # Run tests
    modules = test_imports()
    print()
    
    alarm_found = test_alarm_file()
    print()
    
    test_notification(modules['plyer.notification'])
    print()
    
    test_alarm_sound(modules['playsound'], alarm_found)
    print()
    
    test_threading()
    print()
    
    test_full_alert_sequence(modules)
    print()
    
    # Summary
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    status = {
        'playsound': modules['playsound'] is not None,
        'plyer': modules['plyer.notification'] is not None,
        'alarm.mp3': alarm_found
    }
    
    print(f"Playsound Module: {'✓ Ready' if status['playsound'] else '✗ Missing'}")
    print(f"Plyer Module: {'✓ Ready' if status['plyer'] else '✗ Missing'}")
    print(f"Alarm File: {'✓ Ready' if status['alarm.mp3'] else '✗ Missing'}")
    print()
    
    if all(status.values()):
        print("✓ All systems ready! Alert system should work correctly.")
    else:
        print("⚠ Some components missing. Check SETUP_GUIDE.md for instructions.")
    
    print("=" * 60)

if __name__ == '__main__':
    try:
        run_comprehensive_test()
    except KeyboardInterrupt:
        print("\n\nTest stopped by user.")
    except Exception as e:
        print(f"\n✗ Test error: {str(e)}")
