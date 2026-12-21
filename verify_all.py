import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
checks = []

def add_check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))

# Step 0 checks
for mod in ["numpy", "scipy", "matplotlib", "sqlite3", "spicelib"]:
    try:
        __import__(mod)
        add_check(f"Step 0: import {mod}", True, "OK")
    except Exception as e:
        add_check(f"Step 0: import {mod}", False, str(e))

for cfg in ["config/system.json", "config/noise.json", "results/toolkit_summary.json"]:
    p = ROOT / cfg
    try:
        json.loads(p.read_text(encoding="utf-8-sig"))
        add_check(f"Step 0: valid {cfg}", True, "JSON OK")
    except Exception as e:
        add_check(f"Step 0: valid {cfg}", False, str(e))

passed = sum(1 for _, ok, _ in checks if ok)
for name, ok, detail in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} -- {detail}")
print(f"\nSUMMARY: {passed} / {len(checks)} checks PASSED")
raise SystemExit(0 if passed == len(checks) else 1)
