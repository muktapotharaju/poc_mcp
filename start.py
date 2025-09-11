#!/usr/bin/env python3
"""
ChatBot Startup Script

This script helps you start both the backend and frontend servers.
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

def print_banner():
    """Print the ChatBot banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🤖 ChatBot v1.0.0 🤖                      ║
    ║                                                              ║
    ║  Agentic AI Assistant with RAG & MCP Integration            ║
    ║  Powered by LangGraph, FastAPI, and React                   ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements():
    """Check if required software is installed"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ is required")
        return False
    
    # Check if Node.js is installed
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
        print("✅ Node.js found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Node.js is required but not found")
        return False
    
    # Check if npm is installed
    try:
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
        print("✅ npm found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ npm is required but not found")
        return False
    
    return True

def setup_backend():
    """Setup and start the backend server"""
    print("\n🐍 Setting up backend...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return None
    
    # Check if virtual environment exists
    venv_dir = backend_dir / "venv"
    if not venv_dir.exists():
        print("📦 Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], cwd=backend_dir, check=True)
    
    # Determine the Python executable
    if os.name == "nt":  # Windows
        python_exe = venv_dir / "Scripts" / "python.exe"
        pip_exe = venv_dir / "Scripts" / "pip.exe"
    else:  # Unix/Linux/Mac
        python_exe = venv_dir / "bin" / "python"
        pip_exe = venv_dir / "bin" / "pip"
    
    # Install requirements
    print("📦 Installing Python dependencies...")
    subprocess.run([str(pip_exe), "install", "-r", "requirements.txt"], cwd=backend_dir, check=True)
    
    # Check if .env file exists
    env_file = backend_dir / ".env"
    if not env_file.exists():
        print("⚠️  No .env file found. Please create one based on env.example")
        print("   You can copy env.example to .env and configure your settings")
    
    # Start the backend server
    print("🚀 Starting backend server...")
    backend_process = subprocess.Popen(
        [str(python_exe), "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
        cwd=backend_dir
    )
    
    return backend_process

def setup_frontend():
    """Setup and start the frontend server"""
    print("\n⚛️  Setting up frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return None
    
    # Install npm dependencies
    print("📦 Installing npm dependencies...")
    subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
    
    # Start the frontend server
    print("🚀 Starting frontend server...")
    frontend_process = subprocess.Popen(
        ["npm", "start"],
        cwd=frontend_dir
    )
    
    return frontend_process

def main():
    """Main function"""
    print_banner()
    
    if not check_requirements():
        print("\n❌ Requirements check failed. Please install the required software.")
        sys.exit(1)
    
    processes = []
    
    try:
        # Start backend
        backend_process = setup_backend()
        if backend_process:
            processes.append(("Backend", backend_process))
            print("✅ Backend server started at http://localhost:8000")
        
        # Wait a bit for backend to start
        time.sleep(3)
        
        # Start frontend
        frontend_process = setup_frontend()
        if frontend_process:
            processes.append(("Frontend", frontend_process))
            print("✅ Frontend server started at http://localhost:3000")
        
        print("\n🎉 ChatBot is running!")
        print("📱 Frontend: http://localhost:3000")
        print("🔧 Backend API: http://localhost:8000")
        print("📚 API Docs: http://localhost:8000/docs")
        print("\nPress Ctrl+C to stop all servers")
        
        # Keep the script running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping servers...")
        
        for name, process in processes:
            print(f"🛑 Stopping {name}...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        
        print("✅ All servers stopped")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        
        # Clean up processes
        for name, process in processes:
            print(f"🛑 Stopping {name}...")
            process.terminate()
        
        sys.exit(1)

if __name__ == "__main__":
    main()





