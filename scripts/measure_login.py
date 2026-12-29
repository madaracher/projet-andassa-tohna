"""Measures how long a login takes (US1.1.3: less than 500 ms).

Start the project first (docker compose up --build), then run on your computer:
    python scripts/measure_login.py
The password is typed in the terminal and is not saved.
"""
import getpass
import json
import statistics
import time
import urllib.error
import urllib.request

URL = "http://localhost:8000/api/auth/login"
TRIES = 10

email = input("Email of a test account: ").strip()
password = getpass.getpass("Password (hidden): ")
body = json.dumps({"email": email, "password": password}).encode()

times = []
for number in range(1, TRIES + 1):
    request = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        urllib.request.urlopen(request, timeout=15).read()
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Login refused ({error.code}): {error.read().decode()}")
    except urllib.error.URLError as error:
        raise SystemExit(f"Cannot reach the backend: {error.reason}")
    times.append((time.perf_counter() - start) * 1000)
    print(f"Login {number}: {times[-1]:.0f} ms")

print(f"\nMedian: {statistics.median(times):.0f} ms, slowest: {max(times):.0f} ms")
print("Under 500 ms every time." if max(times) < 500 else "At least one login took 500 ms or more.")
