import subprocess
import time

def run_sync():
    print(f"[{time.ctime()}] Fetching latest sales data and updating AI segments...")
    subprocess.run(["python", "marketing_pipeline.py"])

if __name__ == "__main__":
    # Runs weekly or daily - here set to 24 hours
    while True:
        run_sync()
        time.sleep(86400)