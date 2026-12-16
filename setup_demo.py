import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def clean_demo_data():
    print("\nCleaning old demo data...")
    for name in ["raw_logs.csv", "features.csv", "results.csv", "_ground_truth.csv", "demo_info.json"]:
        path = DATA_DIR / name
        if path.exists():
            path.unlink()
            print("Deleted:", path.name)
    print("Cleanup complete.")


def create_demo_info():
    now = datetime.now()
    info = {
        "simulation_id": now.strftime("SIM-%Y%m%d-%H%M%S"),
        "generated_at": now.strftime("%d.%m.%Y %H:%M:%S"),
        "environment": "PulseIQ Demo",
        "data_source": "Synthetic Audit Logs",
        "status": "Monitoring Active",
    }
    DATA_DIR.mkdir(exist_ok=True)
    with (DATA_DIR / "demo_info.json").open("w", encoding="utf-8") as file:
        json.dump(info, file, indent=4)
    print("Created demo_info.json")


def run_step(description, script):
    print("\n==============================")
    print(description)
    print("==============================")
    result = subprocess.run([sys.executable, str(BASE_DIR / script)], cwd=BASE_DIR)
    if result.returncode != 0:
        raise RuntimeError(f"{description} failed (exit code {result.returncode}).")


def create_demo():
    """Regenerate the synthetic PulseIQ demo dataset."""
    DATA_DIR.mkdir(exist_ok=True)
    clean_demo_data()
    run_step("Generating new audit logs", "generators/generate_raw_logs.py")
    run_step("Building ML features", "generators/build_features.py")
    run_step("Running Isolation Forest evaluation", "detection/isolation_forest.py")
    create_demo_info()
    print("\nDemo data ready!")


if __name__ == "__main__":
    print("PulseIQ Demo Setup")
    create_demo()