"""Start the API and the UI together, with one log file: python run.py"""
import os
import subprocess
import sys
from datetime import datetime

os.environ["LOG_NAME"] = f"logs_{datetime.now():%Y%m%d_%H%M%S}.txt"
api = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app"])
try:
    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])
except KeyboardInterrupt:
    pass
finally:
    api.terminate()