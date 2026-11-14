import subprocess
import sys
from pathlib import Path

# Find the folder containing this file.
project_folder = Path(__file__).resolve().parent

# Find the Streamlit application.
app_file = project_folder / "app.py"

# Launch Streamlit using the current Python interpreter.
subprocess.Popen([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    str(app_file)
])

print("Starting the Streamlit dashboard...")
print("Open http://localhost:8501 in your browser.")
