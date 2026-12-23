from pathlib import Path
import json, sqlite3, subprocess

root = Path(".").resolve()
checks = []
def chk(name, ok, detail=""):
    checks.append((name, bool(ok), detail))

# 1) Required core files & plots
req_files = [
    "config/system.json", "config/noise.json",
    "src/receiver_model.py", "c/peak_finder.c",
    "circuits/step09_rx_ac.sch", "circuits/step09_mixer_if_test.sch",
    "circuits/step09_rx_full.sch", "circuits/step09_rx_full.cir",
    "results/step01_chirp_range.png", "results/step02_dechirp_snr.png",
    "results/step03_platform_echoes.png", "results/step04_sar_5targets.png",
    "results/step05_foliage.png", "results/step06_nav_error.png",
    "results/step07_truck_vs_drone.png", "results/step09_friis_qucs.png",
    "results/step10_if_ac.npz", "results/step10_receiver_model.png",
    "results/step11_circuit_in_loop.png", "results/step12_version_a_vs_b.png",
    "results/step12_drone_truck_obstacles.png", "results/toolkit_summary.json",
    "sql/runs.db",
]
missing = [f for f in req_files if not (root / f).exists()]
chk("Required files & plots", len(missing) == 0,
    f"{len(req_files)-len(missing)}/{len(req_files)} present" + (f" | missing: {missing}" if missing else ""))

# 2) Friis NF gate
noise = json.loads((root / "config/noise.json").read_text(encoding="utf-8-sig"))
chk("Friis NF (config/noise.json)", abs(noise["NF_total_dB"] - 2.366) <= 0.1,
    f"NF={noise['NF_total_dB']:.3f} dB")

# 3) Summary JSON gates (Steps 9-12)
s = json.loads((root / "results/toolkit_summary.json").read_text(encoding="utf-8-sig"))
s9, s10, s11, s12 = s["step09_qucs"], s["step10_receiver_model"], s["step11_circuit_in_loop"], s["step12_ab_sweeps"]
chk("Step 9: 20-delay Ngspice sweep",
    s9["sweep_20_passed"] == "20/20" and s9["sweep_20_max_err_pct"] <= 5.0,
    f"{s9['sweep_20_passed']}, max err={s9['sweep_20_max_err_pct']:.2f}%, rej@1MHz={s9['lpf_rej_1MHz_dB']} dB")
chk("Step 10: 600kHz LPF & 10-pulse",
    s10["ten_pulse_passed"] == "10/10" and s10["ten_pulse_max_rms_pct"] <= 5.0,
    f"fc={s10['lpf_fc_nom_kHz']} kHz, {s10['ten_pulse_passed']}, max RMS={s10['ten_pulse_max_rms_pct']:.2f}%")
chk("Step 11: 128-pulse circuit-in-loop",
    s11["passed"] and s11["max_peak_diff_dB"] <= 1.0 and s11["max_pos_diff_px"] <= 1.0,
    f"{s11['n_pulses']}p, max dB={s11['max_peak_diff_dB']:.2f}, dpx={s11['max_pos_diff_px']:.2f}")
chk("Step 12: A vs B + Obstacle map",
    s12["drone_detected"] == 3 and s12["truck_detected"] == 1,
    f"Drone={s12['drone_detected']}/4, Truck={s12['truck_detected']}/4")

# 4) SQLite integrity (all 3 tables)
conn = sqlite3.connect(root / "sql/runs.db")
n_runs = conn.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
n_s9   = conn.execute("SELECT COUNT(*) FROM qucs_step09_runs").fetchone()[0]
n_s12  = conn.execute("SELECT COUNT(*) FROM step12_ab_sweeps").fetchone()[0]
conn.close()
chk("SQLite runs.db (>=200 rows)", (n_runs + n_s9 + n_s12) >= 200,
    f"runs={n_runs} + step09={n_s9} + step12={n_s12} = {n_runs+n_s9+n_s12} total")

# 5) C peak_finder warning-free compile check
r = subprocess.run(["gcc", "-Wall", "-Wextra", "-O2", "c/peak_finder.c", "-o", "c/peak_finder_check.exe"],
                   capture_output=True, text=True)
chk("C peak_finder.c (0 warnings)", r.returncode == 0 and r.stderr.strip() == "",
    "clean compile" if r.returncode == 0 else r.stderr[:80])
p_tmp = root / "c/peak_finder_check.exe"
if p_tmp.exists():
    p_tmp.unlink()

print("\n=== SAR-TOOLKIT v1.0.0 VERIFICATION ===")
passed = 0
for name, ok, detail in checks:
    status = "PASS" if ok else "FAIL"
    passed += int(ok)
    print(f"  [{status}] {name:34s} | {detail}")
print(f"\nTOTAL: {passed}/{len(checks)} PASS")
assert passed == len(checks), "Some checks failed!"
