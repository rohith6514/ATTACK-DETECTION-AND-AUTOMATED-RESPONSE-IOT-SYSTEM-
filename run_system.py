import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

programs = [
    "backend/collector.py",
    "iot_simulator/device1.py",
    "iot_simulator/device2.py"
]

processes = []
log_files = []

try:
    print("\n======================================")
    print(" IOT CYBERSECURITY MONITORING SYSTEM")
    print("======================================", flush=True)

    for index, program in enumerate(programs):

        path = ROOT / program
        log_path = LOG_DIR / f"component_{index + 1}.log"

        log_file = open(log_path, "a", encoding="utf-8")
        log_files.append(log_file)

        process = subprocess.Popen(
            [sys.executable, "-u", str(path)],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            stdout=log_file,
            stderr=subprocess.STDOUT
        )

        processes.append(process)

        print(f"Started: {program}", flush=True)
        time.sleep(2)

    while True:

        print("\n========== CONTROL MENU ==========")
        print("1. Simulate MQTT Message Flooding")
        print("2. Continue Normal Monitoring")
        print("3. Stop System")
        print("==================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":

            print("\nStarting attack simulation...\n")

            subprocess.run(
                [sys.executable, "-u",
                 str(ROOT / "attack_simulator/attack.py")],
                cwd=ROOT
            )

        elif choice == "2":

            print("Normal monitoring continues.")

        elif choice == "3":

            break

        else:

            print("Invalid choice. Enter 1, 2 or 3.")

except KeyboardInterrupt:
    print("\nStopping system...")

finally:

    for process in processes:
        if process.poll() is None:
            process.terminate()

    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

    for log_file in log_files:
        log_file.close()

    print("IoT Cybersecurity System stopped.")