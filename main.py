"""
main.py
-------
Entry point for the Digital Communications Simulator.

Runs all simulations in sequence and saves results to results/plots/.

Usage
-----
    python main.py              # full run
    python main.py --quick      # reduced sample count (faster demo)
    python main.py --only ber   # run only BER simulations (AWGN and Rayleigh)
    python main.py --only const # run only constellation simulation
    python main.py --only ray   # run only the Rayleigh fading demo
"""

import argparse
import os
import sys
import time

# ── make sure the project root is on the path ───────────────────────────────
ROOT = os.path.dirname(__file__)
sys.path.insert(0, ROOT)

from simulations.ber_vs_snr           import run as run_ber, run_rayleigh as run_ber_rayleigh
from simulations.rayleigh_demo            import run as run_rayleigh_demo
from simulations.constellation_examples import (
    plot_clean_noisy, plot_snr_sweep,
)

BANNER = r"""
╔══════════════════════════════════════════════════════╗
║   Digital Communications Simulator                   ║
║   BPSK · QPSK · 16-QAM · 64-QAM | AWGN · Rayleigh    ║
╚══════════════════════════════════════════════════════╝
"""


def main():
    parser = argparse.ArgumentParser(description="Digital Communications Simulator")
    parser.add_argument("--only",  choices=["ber", "const", "ray"], default=None,
                        help="Run only one simulation module.")
    parser.add_argument("--quick", action="store_true",
                        help="Reduce sample count for a faster demo run.")
    args = parser.parse_args()

    print(BANNER)
    os.makedirs(os.path.join(ROOT, "results", "plots"), exist_ok=True)

    t0 = time.time()
    n_bits = 20_000 if args.quick else 200_000

    run_ber_flag   = args.only in (None, "ber")
    run_const_flag = args.only in (None, "const")
    run_ray_flag   = args.only in (None, "ray")

    if run_ber_flag:
        print("── BER vs Eb/N0 simulation ──────────────────────────")
        run_ber(save=True, n_bits=n_bits)

        print("\n── BER vs Eb/N0: AWGN vs Rayleigh fading ───────────")
        run_ber_rayleigh(save=True, n_bits=2 * n_bits)

    if run_ray_flag:
        print("\n── Rayleigh fading demo ─────────────────────────────")
        run_rayleigh_demo(save=True)

    if run_const_flag:
        print("\n── Constellation diagrams ───────────────────────────")
        print("  Generating clean vs noisy  (SNR = 10 dB) …")
        plot_clean_noisy(snr_db=10, save=True)
        print("  Generating SNR sweep for 16-QAM …")
        plot_snr_sweep("16-QAM", save=True)

    elapsed = time.time() - t0
    print(f"\n✓  All simulations complete in {elapsed:.1f}s")
    print(f"   Plots saved to  →  {os.path.join(ROOT, 'results', 'plots')}/")


if __name__ == "__main__":
    main()
