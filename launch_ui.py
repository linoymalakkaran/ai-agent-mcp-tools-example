"""
Quick launcher for the AI Agent Streamlit app.
Run this to start the web interface with proper environment setup.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_venv():
    """Check if virtual environment exists and activate it."""
    venv_path = Path(".venv")
    if venv_path.exists():
        if os.name == 'nt':  # Windows
            activate_script = venv_path / "Scripts" / "activate.bat"
            python_exe = venv_path / "Scripts" / "python.exe"
        else:  # Unix/Linux/macOS
            activate_script = venv_path / "bin" / "activate"
            python_exe = venv_path / "bin" / "python"
        
        if python_exe.exists():
            print("✅ Found virtual environment at .venv")
            return str(python_exe)
    
    print("❌ Virtual environment not found at .venv")
    create = input("Create virtual environment? (y/n): ").lower().strip()
    if create == 'y':
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", ".venv"])
        return check_venv()  # Recursive call to check again
    
    return sys.executable

def check_dependencies(python_exe):
    """Check if required packages are installed."""
    try:
        result = subprocess.run([python_exe, "-c", 
            "import streamlit, openai, requests; from dotenv import load_dotenv; print('All dependencies found')"],
            capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ All dependencies are installed")
            return True
        else:
            print("❌ Some dependencies are missing")
            return False
    except Exception as e:
        print(f"❌ Error checking dependencies: {e}")
        return False

def install_dependencies(python_exe):
    """Install required packages."""
    print("📦 Installing required packages...")
    try:
        result = subprocess.run([python_exe, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Dependencies installed successfully")
            return True
        else:
            print(f"❌ Failed to install dependencies: {result.stderr}")
            return False
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        return False

def check_env_file():
    """Check if .env file exists and suggest creation."""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  No .env file found.")
        create = input("Create .env file from template? (y/n): ").lower().strip()
        if create == 'y':
            env_example = Path(".env.example")
            if env_example.exists():
                env_file.write_text(env_example.read_text())
                print("✅ .env file created!")
                print("💡 Note: For Ollama (default), no API keys are required!")
                print("🔧 Make sure Ollama is running with: ollama serve")
                return True  # Changed to True since Ollama doesn't need API keys
            else:
                print("❌ .env.example not found")
                return False
        else:
            print("💡 Note: For Ollama (default), .env file is optional!")
            return True  # Ollama doesn't require .env file
    
    print("✅ .env file found")
    return True

def main():
    """Main launcher function."""
    print("🤖 AI Agent Streamlit Launcher")
    print("===============================")
    
    # Check and setup virtual environment
    python_exe = check_venv()
    
    # Check dependencies
    if not check_dependencies(python_exe):
        print("📦 Installing missing dependencies...")
        if not install_dependencies(python_exe):
            print("❌ Failed to install dependencies.")
            print("💡 Try manually: .venv/Scripts/python -m pip install -r requirements.txt")
            return
    
    # Check environment file (optional for Ollama)
    check_env_file()
    
    # Launch Streamlit app
    print("\n🚀 Starting AI Agent Streamlit app...")
    print("🌐 The app will open in your web browser at http://localhost:8501")
    print("🔧 Make sure Ollama is running: ollama serve")
    print("⏹️  Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Use the virtual environment Python to run Streamlit
        subprocess.run([python_exe, "-m", "streamlit", "run", "streamlit_app.py", 
                       "--server.address", "localhost", "--server.port", "8501"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped gracefully.")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Alternative: try running manually:")
        print(f"   {python_exe} -m streamlit run streamlit_app.py")

if __name__ == "__main__":
    main()
