"""Run Phase 1 end to end: boundaries, weather, energy, then the map.

    python run_all.py

A step that fails (e.g. a free API is down) is reported and the rest still run.
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
STEPS = ["fetch_boundaries.py", "fetch_weather.py", "fetch_energy.py", "build_map.py"]

failed = []
for step in STEPS:
    print(f"\n=== {step} ===")
    if subprocess.run([sys.executable, str(SRC / step)], cwd=SRC).returncode != 0:
        failed.append(step)

print("\nDone." if not failed else f"\nFinished with failures in: {', '.join(failed)}")
