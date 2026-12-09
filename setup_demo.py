import subprocess
import sys
import os
from datetime import datetime
import json

def clean_demo_data():
    print("\nCleaning old demo data...")

    files = [
        "data/raw_logs.csv",
        "data/features.csv",
        "data/results.csv",
        "data/_ground_truth.csv",
        "data/demo_info.json"
    ]

    for file in files:
        if os.path.exists(file):
            os.remove(file)
            print("Deleted:", file)

    print("Cleanup complete.")

from datetime import datetime

def create_demo_info():

    now = datetime.now()
    simulation_id = now.strftime("SIM-%Y%m%d-%H%M%S")

    info = {
        "simulation_id": simulation_id,
        "generated_at": now.strftime("%d.%m.%Y %H:%M:%S"),
        "environment": "PulseIQ Demo",
        "data_source": "Synthetic Audit Logs",
        "status": "Monitoring Active"
    }

    with open(
        "data/demo_info.json",
        "w"
    ) as file:

        json.dump(
            info,
            file,
            indent=4
        )

    print("Created demo_info.json")

def run_step(description, command):
    print("\n==============================")
    print(description)
    print("==============================")

    result = subprocess.run(
        command,
        shell=True
    )

    if result.returncode != 0:
        print("ERROR:", description)
        sys.exit(1)

print("PulseIQ Demo Setup")

clean_demo_data()

run_step(
    "Generating new audit logs",
    "py generators/generate_raw_logs.py"
)

run_step(
    "Building ML features",
    "py generators/build_features.py"
)

run_step(
    "Running Isolation Forest evaluation",
    "py detection/isolation_forest.py"
)

create_demo_info()
print("\nDemo data ready!")

def create_demo():

    print("PulseIQ Demo Setup")
    clean_demo_data()

    run_step(
        "Generating new audit logs",
        "py generators/generate_raw_logs.py"
    )

    run_step(
        "Building ML features",
        "py generators/build_features.py"
    )

    run_step(
        "Running Isolation Forest evaluation",
        "py detection/isolation_forest.py"
    )

    create_demo_info()
    print("\nDemo data ready!")

    if __name__ == "__main__":
        create_demo()





