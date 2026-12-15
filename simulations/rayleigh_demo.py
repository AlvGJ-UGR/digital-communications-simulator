"""
simulations/rayleigh_demo.py
-----------------------------
Visual tour of the flat Rayleigh fading channel implemented in
`src/channel/rayleigh.py`.

Generates `results/plots/rayleigh_fading_demo.png` with four panels:

    (a) Distribution of the fading amplitude |h| against the theoretical
        Rayleigh pdf  f(a) = 2a·exp(-a²).
    (b) The fading envelope 20·log10|h| over consecutive symbols, showing the
        deep fades (drops of more than 10 dB below the mean) that cause bursts
        of errors.
    (c) 16-QAM received through AWGN only.
    (d) 16-QAM received through Rayleigh fading + ideal zero-forcing
        equalisation, at the same average SNR. The equaliser divides by h, so
        the noise is amplified whenever |h| is small and the cloud of points
        spreads radially.

Usage:
    python -m simulations.rayleigh_demo
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.bits_generator import generate_bits
from src.modulation     import bpsk_mod, qam_mod
from src.channel        import awgn, rayleigh_channel

_GRID  = "#0D0D1A"
_TEXT  = "#E0E0E0"
_CLEAN = "#00B4D8"
_NOISY = "#7B61FF"
_ALERT = "#F72585"


def _style(ax, title):
    ax.set_facecolor(_GRID)
    ax.set_title(title, color=_TEXT, fontsize=11, pad=8)
    ax.tick_params(colors=_TEXT, labelsize=8)
    ax.grid(True, color="#2A2A3E", linewidth=0.5)
    for sp in ax.spines.values():
        sp.set_edgecolor("#444455")


def run(save: bool = True, snr_db: float = 20.0) -> plt.Figure:
    np.random.seed(7)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5), facecolor=_GRID)

    # ── (a) amplitude distribution ──────────────────────────────────────────
    ones = np.ones(200_000, dtype=complex)
    _, h = rayleigh_channel(ones, snr_db)
    amp = np.abs(h)
    ax = axes[0, 0]
    ax.hist(amp, bins=80, density=True, color=_NOISY, alpha=0.75,
            label="Simulated |h|")
    a = np.linspace(0, amp.max(), 400)
    ax.plot(a, 2 * a * np.exp(-a ** 2), color=_CLEAN, lw=2,
            label=r"Rayleigh pdf  $2a\,e^{-a^2}$")
    _style(ax, "(a) Fading amplitude |h| follows a Rayleigh distribution")
    ax.set_xlabel("|h|", color=_TEXT)
    ax.set_ylabel("Probability density", color=_TEXT)
    p_deep = np.mean(amp ** 2 < 0.1)
    ax.text(0.97, 0.62,
            f"E[|h|²] = {np.mean(amp ** 2):.2f}\n"
            f"P(power < −10 dB) = {100 * p_deep:.1f} %\n"
            f"(theory: {100 * (1 - np.exp(-0.1)):.1f} %)",
            transform=ax.transAxes, ha="right", va="top", color=_TEXT, fontsize=9)
    ax.legend(facecolor="#1A1A2E", labelcolor=_TEXT, fontsize=8, framealpha=0.85)

    # ── (b) fading envelope in time ─────────────────────────────────────────
    n_sym = 300
    _, h_t = rayleigh_channel(np.ones(n_sym, dtype=complex), snr_db)
    env_db = 20 * np.log10(np.abs(h_t))
    ax = axes[0, 1]
    ax.plot(env_db, color=_NOISY, lw=0.9)
    ax.axhline(-10, color=_ALERT, ls="--", lw=1.2, label="−10 dB (deep fade)")
    ax.fill_between(np.arange(n_sym), env_db, -10, where=env_db < -10,
                    color=_ALERT, alpha=0.5)
    ax.set_ylim(-35, 8)
    _style(ax, "(b) Fading envelope: deep fades cause bursts of errors")
    ax.set_xlabel("Symbol index", color=_TEXT)
    ax.set_ylabel("20·log10 |h|  (dB)", color=_TEXT)
    ax.legend(facecolor="#1A1A2E", labelcolor=_TEXT, fontsize=8, framealpha=0.85)

    # ── (c) and (d) 16-QAM: AWGN vs Rayleigh + ZF ───────────────────────────
    n = 12_000
    bits = generate_bits(n * 4)
    tx = qam_mod(bits, M=16)
    rx_awgn = awgn(tx, snr_db)
    rx_ray, _ = rayleigh_channel(tx, snr_db)
    ideal = np.unique(tx)

    for ax, rx, title in (
        (axes[1, 0], rx_awgn, f"(c) 16-QAM over AWGN  (Es/N0 = {snr_db:.0f} dB)"),
        (axes[1, 1], rx_ray,  f"(d) 16-QAM over Rayleigh + ZF  (average Es/N0 = {snr_db:.0f} dB)"),
    ):
        ax.scatter(rx.real, rx.imag, s=3, alpha=0.3, color=_NOISY)
        ax.scatter(ideal.real, ideal.imag, s=60, zorder=5, color=_CLEAN,
                   edgecolors="white", lw=0.5)
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-1.8, 1.8)
        ax.set_aspect("equal")
        _style(ax, title)
        ax.set_xlabel("In-phase (I)", color=_TEXT)
        ax.set_ylabel("Quadrature (Q)", color=_TEXT)

    fig.suptitle("Flat Rayleigh fading channel", color=_TEXT, fontsize=15, y=0.995)
    plt.tight_layout()

    if save:
        out = os.path.join(os.path.dirname(__file__), "..", "results", "plots",
                           "rayleigh_fading_demo.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=_GRID)
        print(f"  Saved → {os.path.abspath(out)}")
    return fig


if __name__ == "__main__":
    print("Generating Rayleigh fading demo …")
    run()
    print("Done.")
