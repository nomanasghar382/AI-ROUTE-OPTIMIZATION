"""Run the AI Route Optimization System from the project root."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
print(f"Starting AI Route System from: {ROOT}")
print(f"main.py path: {ROOT / 'gui' / 'main.py'}")

from gui import main  # noqa: F401 - importing main starts the Tkinter app
