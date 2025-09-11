#!/usr/bin/env python3
"""
Test script to verify the ChatBot logging system
"""

import requests
import json
import time

def test_backend_logging():
    """Test backend logging endpoints"""
    base_url = "http://localhost:8000"
    
    print("Testing Backend Logging...")
    print("=" * 50)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Health check: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")
    
    # Test API info endpoint
    try:
        response = requests.get(f"{base_url}/api/info")
        print(f"API info: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"API info failed: {e}")
    
    # Test chat endpoint
    try:
        chat_data = {
            "message": "Hello, this is a test message for logging",
            "conversation_id": "test_conversation_123",
            "user_id": "test_user"
        }
        response = requests.post(f"{base_url}/api/chat/send", json=chat_data)
        print(f"Chat message: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {result.get('message', 'No message')[:50]}...")
    except Exception as e:
        print(f"Chat message failed: {e}")
    
    # Test frontend logging endpoint
    try:
        log_data = {
            "timestamp": time.time(),
            "level": "info",
            "message": "Test frontend log message",
            "data": {"test": "data"},
            "userAgent": "Test User Agent",
            "url": "http://localhost:3000",
            "sessionId": "test_session_123"
        }
        response = requests.post(f"{base_url}/api/logs", json=log_data)
        print(f"Frontend log: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Frontend log failed: {e}")
    
    print("\nBackend logging test completed!")
    print("Check the logs directory for log files.")

def test_log_files():
    """Check if log files are being created"""
    import os
    from pathlib import Path
    
    print("\nChecking Log Files...")
    print("=" * 50)
    
    logs_dir = Path("logs")
    if logs_dir.exists():
        print(f"Logs directory found: {logs_dir.absolute()}")
        for log_file in logs_dir.glob("*.log"):
            size = log_file.stat().st_size
            print(f"  {log_file.name}: {size} bytes")
    else:
        print("Logs directory not found!")

if __name__ == "__main__":
    test_backend_logging()
    test_log_files()



