# Changelog

## v1.0.0 
Complete verified Version A (Steps 0–9) and Version B (Steps 10–13) baseline with V1 hardware-realism upgrades and wireless data-link BER stage.

- **Steps 0–8:** Repo skeleton, `config/system.json`, chirp/dechirp compression, 601-pulse raw echoes, 5-target back-projection SAR, P/L/X foliage experiment (ITU-R P.833 assumed), `0–2λ` nav-error sweep (`−3 dB = 0.064λ`), drone vs truck geometry, SQLite `runs.db` (`172` rows, 4 queries), and warning-free `c/peak_finder.c` (`10/10` exact).
- **Step 9 (`3a28a8e`):** Hand-built 4-terminal NMOS receiver chain in Qucs-S 26.2 / Ngspice-47, Friis `NF = 2.366 dB`, nominal & `+5%` R/C AC corner, `61.4 dB` rejection `@ 1 MHz`, and 20-delay sweep (`20/20 PASS`, `max 0.71%`).
- **Step 10 (`2012f5d`):** Scaled `602.6 kHz` 4th-order Butterworth IF LPF, `src/receiver_model.py` (`10/10 PASS`, `max 0.20%` RMS diff), `[−1.54, +2.07] V` rail clipping, `12/14-bit` ADC SQNR (`73.1 / 85.2 dB`), LO/DC offset blocking, and V1 `rf-subsystems` data-link BER stage.
- **Step 11 (`6d73889`):** Full `128`-pulse real Ngspice circuit-in-the-loop SAR showcase (`11.0 s`, `0` failures, `max Δ = 0.01 dB`, `Δpx = 0.00`).
- **Step 12 (`4decdde`):** Version A vs B sweeps (`cutoff`, `gain`, `clip`, `data-link`), 20-seed P/L/X foliage table (`L-band: 90% → 45%`), and Drone (`3/4`) vs Truck (`1/4`) multi-object obstacle visibility map.
- **Step 13:** `verify_all.py` (`8/8 PASS`, `204` SQLite rows), `README.md`, `CHANGELOG.md`, 2-page PDF test report, and `v1.0.0` release tag.
