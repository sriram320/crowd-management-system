import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def test_health():
    print("[TEST] Checking API Health...")
    try:
        resp = requests.get(f"{BASE_URL}/api/volunteers")
        if resp.status_code == 200:
            print("[SUCCESS] API is UP")
            return True
        else:
            print(f"[FAIL] API returned {resp.status_code}")
    except Exception as e:
        print(f"[ERROR] API Connection Failed: {e}")
    return False

def test_dashboard():
    print("[TEST] Checking Dashboard...")
    try:
        resp = requests.get(f"{BASE_URL}/dashboard")
        if resp.status_code == 200:
            print("[SUCCESS] Dashboard is accessible")
            return True
        else:
            print(f"[FAIL] Dashboard returned {resp.status_code}")
    except Exception as e:
        print(f"[ERROR] Dashboard Connection Failed: {e}")
    return False

if __name__ == "__main__":
    print("Waiting for system to stabilize...")
    for i in range(10):
        if test_health() and test_dashboard():
            print("\n🚀 SYSTEM IS READY FOR TESTING!")
            break
        time.sleep(5)
    else:
        print("\n⚠️ System did not become ready in time.")
