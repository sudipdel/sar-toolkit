# L/P-Band SAR Simulation & Receiver Front-End Toolkit (`v1.0.0`)

End-to-end simulated L/P/X-band FMCW Synthetic Aperture Radar (SAR) toolkit combining **Python DSP**, **Qucs-S 26.2 / Ngspice-47** hand-built 4-terminal NMOS receiver circuits, **C** peak detection, **SQLite** experiment logging, and a **V1 wireless data-link BER stage** aligned with [`sudipdel/rf-subsystems`](https://github.com/sudipdel/rf-subsystems).

> **Honest Scope & Simulation Labels**
> - All radar imagery, foliage losses, and hardware waveforms are **simulated** (not flight-measured data).
> - **Simulator note:** Replaces LTspice with **Qucs-S 26.2.0 (`Ngspice-47`)** using hand-built 4-terminal NMOS schematics (`circuits/*.sch`).
> - Step 9 runs a **scaled `1 MHz / 1 ms` baseband/IF validation circuit** (not a `1.3 GHz` transient carrier); Step 10 scales the same 4th-order Butterworth Sallen-Key LPF to **`602.6 kHz`** for the `240â€“420 kHz` radar IF band.
> - Foliage attenuation values are **assumed ITU-R P.833-style two-way losses** (`P = 2.5 dB`, `L = 11.0 dB`, `X = 28.0 dB`).
> - Step 12.1 (`step12_drone_truck_obstacles.png`) is a **geometric shadow + analytical Version B SNR visibility map** distinct from the raw back-projected SAR images in Steps 4, 7, and 11.

## Verified `v1.0.0` Results (`verify_all.py`: `8/8 PASS`)

| Layer | Key Verified Metric |
| :--- | :--- |
| **Chirp & Range (Steps 1â€“2)** | L/X `0.749 m` res, P `2.498 m` res; Hann `PSLR âˆ’30.6 dB`; `100%` det @ `10 dB` SNR |
| **Raw Echoes & BP SAR (Steps 3â€“4)** | `601` pulses, `dx = 5.00 cm â‰¤ Î»/4`, `R0 = 246.22 m` (`0.000 cm` err); 5/5 targets `0.000 m` err |
| **Foliage & Nav Error (Steps 5â€“6)** | 30-trial P/L/X (`100% / 100% / 0%` under canopy); `âˆ’3 dB` nav error `0.064Î» (1.48 cm)` |
| **Drone vs Truck (Step 7)** | Drone `23.96Â°` (`6.75 m` shadow) vs Truck `0.51Â°` (`337.5 m` shadow) |
| **SQLite & C (Steps 8â€“12)** | **`204` total rows** (`runs=172`, `qucs_step09_runs=20`, `step12_ab_sweeps=12`); `c/peak_finder.c`: `0` warnings, `10/10` exact |
| **Friis & Ngspice RX (Step 9)** | **`NF = 2.366 dB`**, LNA `+19.83 dB`, LPF `133.4 kHz` (`+5%`: `118.9 kHz`), `61.4 dB` rej `@ 1 MHz`, **`20/20 PASS` (`max 0.71%`)** |
| **Version B Model (Step 10)** | `fc = 602.6 kHz` (`+5%`: `549.5 kHz`), **`10/10` Ngspice pulses (`max 0.20%` RMS diff)**, rail `[âˆ’1.54, +2.07] V`, `12/14-bit` ADC (`73.1 / 85.2 dB`), V1 data-link (`44.8 dB` IF-filter vs `8.6 dB` H2) |
| **128-Pulse Showcase (Step 11)** | **`128/128` real Ngspice pulses in `11.0 s`**, **`max Î” = 0.01 dB`**, **`Î”px = 0.00`** |
| **A vs B & Obstacles (Step 12)** | L-band canopy `Pd`: `90% â†’ 45%` (with real NF + droop); Drone `3/4` vs Truck `1/4` detected |

## Key Visuals

[results/step09_friis_qucs.png]

*Step 9: Qucs-S 26.2 / Ngspice-47 hand-built NMOS cascade — AC + 5% corner, steady beat, FFT (50.05 kHz, 0.10% err), and 20-delay sweep (20/20 PASS).*

[results/step10_receiver_model.png]

*Step 10: Scaled 602.6 kHz 4th-order Butterworth IF section, 10-pulse Ngspice match (max 0.20%), NMOS soft-compression vs hard clipping, and V1 data-link BER impact.*

![](results/step11_circuit_in_loop.png)

*Step 11: 128-pulse L-band SAR showcase — Ideal vs receiver_model.py vs real Ngspice (128/128 PASS, max Δ = 0.01 dB, Δpx = 0.00).*

![](results/step12_version_a_vs_b.png)

*Step 12: Version A vs Version B sweeps across LPF cutoff, amplifier gain, rail clipping, and V1 data-link BER (12-bit echo packets).*

![](results/step12_drone_truck_obstacles.png)

*Step 12 Bonus: Multi-object obstacle visibility (geometric shadow + analytical Version B SNR) — Drone 3/4 detected vs Truck 1/4 detected.*

## Quickstart

```bash
python verify_all.py
```

Requires Python 3.10+ (`numpy`, `scipy`, `matplotlib`), GCC (`gcc -Wall -Wextra -O2 c/peak_finder.c`), and Qucs-S 26.2.0 (`ngspice_con.exe`) to re-run circuit notebooks.

