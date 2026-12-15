"""
simulations/ber_vs_snr.py
--------------------------
BER vs Eb/N0 sweeps for BPSK, QPSK, 16-QAM and 64-QAM.

Two experiments are provided:

    run()           AWGN channel                     -> results/plots/ber_vs_snr.png
    run_rayleigh()  AWGN vs flat Rayleigh fading     -> results/plots/ber_rayleigh.png

IMPORTANT – SNR conventions
    * The channel functions (`awgn`, `rayleigh_channel`) take the SNR **per
      symbol** (Es/N0).
    * The theoretical curves and the plots use **Eb/N0**.
    * `simulate_ber` converts between the two with `eb_n0_to_snr`
      (Es/N0 [dB] = Eb/N0 [dB] + 10·log10(bits per symbol)).

Usage:
    python -m simulations.ber_vs_snr
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.bits_generator         import generate_bits
from src.modulation             import bpsk_mod, qpsk_mod, qam_mod
from src.channel                import awgn, rayleigh_channel
from src.demodulation           import bpsk_demod, qpsk_demod, qam_demod
from src.metrics.ber            import (ber, ber_bpsk_theory, ber_qpsk_theory,
                                        ber_qam_theory, ber_rayleigh_theory)
from src.utils.snr_tools        import eb_n0_to_snr

# ── simulation parameters ───────────────────────────────────────────────────
N_BITS        = 200_000                 # bits per SNR point (AWGN)
SNR_RANGE     = np.arange(-4, 22, 1)    # Eb/N0 in dB (AWGN)
N_BITS_RAY    = 400_000                 # bits per SNR point (Rayleigh)
SNR_RANGE_RAY = np.arange(0, 37, 3)     # Eb/N0 in dB (Rayleigh needs a wider range)
BER_FLOOR     = 1e-6                    # stop plotting below this

# ── colour palette ──────────────────────────────────────────────────────────
_GRID   = "#0D0D1A"
_TEXT   = "#E0E0E0"
COLORS  = {
    "BPSK":   "#00B4D8",
    "QPSK":   "#7B61FF",
    "16-QAM": "#F72585",
    "64-QAM": "#FFB703",
}

# Bits per symbol and constellation order of each scheme
_SCHEMES = {
    "BPSK":   dict(M=2,  k=1),
    "QPSK":   dict(M=4,  k=2),
    "16-QAM": dict(M=16, k=4),
    "64-QAM": dict(M=64, k=6),
}


def _modulate(modname: str, bits: np.ndarray) -> np.ndarray:
    if modname == "BPSK":
        return bpsk_mod(bits).astype(complex)
    if modname == "QPSK":
        return qpsk_mod(bits)
    return qam_mod(bits, M=_SCHEMES[modname]["M"])


def _demodulate(modname: str, rx: np.ndarray) -> np.ndarray:
    if modname == "BPSK":
        return bpsk_demod(rx)
    if modname == "QPSK":
        return qpsk_demod(rx)
    return qam_demod(rx, M=_SCHEMES[modname]["M"])


def theory_awgn(modname: str, eb_n0_db: np.ndarray) -> np.ndarray:
    if modname == "BPSK":
        return ber_bpsk_theory(eb_n0_db)
    if modname == "QPSK":
        return ber_qpsk_theory(eb_n0_db)
    return ber_qam_theory(eb_n0_db, M=_SCHEMES[modname]["M"])


def theory_rayleigh(modname: str, eb_n0_db: np.ndarray) -> np.ndarray:
    return ber_rayleigh_theory(eb_n0_db, M=_SCHEMES[modname]["M"])


def simulate_ber(modname: str, snr_range: np.ndarray, n_bits: int,
                 channel: str = "awgn") -> np.ndarray:
    """
    Run a Monte-Carlo BER simulation for one modulation scheme.

    Parameters
    ----------
    modname   : "BPSK", "QPSK", "16-QAM" or "64-QAM".
    snr_range : Eb/N0 values in dB.
    n_bits    : bits per SNR point (rounded down to a multiple of log2 M).
    channel   : "awgn" or "rayleigh".
    """
    if modname not in _SCHEMES:
        raise ValueError(f"Unknown modulation: {modname}")
    if channel not in ("awgn", "rayleigh"):
        raise ValueError(f"Unknown channel: {channel}")

    k = _SCHEMES[modname]["k"]
    n = (n_bits // k) * k
    ber_sim = []

    for eb_n0_db in snr_range:
        bits = generate_bits(n)
        tx   = _modulate(modname, bits)

        # The channels expect the SYMBOL SNR (Es/N0), the plots use Eb/N0.
        es_n0_db = eb_n0_to_snr(eb_n0_db, k)

        if channel == "awgn":
            rx = awgn(tx, es_n0_db)
        else:
            rx, _ = rayleigh_channel(tx, es_n0_db)

        b = ber(bits, _demodulate(modname, rx))
        ber_sim.append(max(b, 1e-7))   # avoid log(0)

    return np.array(ber_sim)


def _style_axes(ax, title, xlim, ylim):
    ax.set_xlabel("$E_b/N_0$ (dB)", color=_TEXT, fontsize=12)
    ax.set_ylabel("Bit Error Rate (BER)", color=_TEXT, fontsize=12)
    ax.set_title(title, color=_TEXT, fontsize=14, pad=12)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(True, which="both", color="#2A2A3E", linewidth=0.6)
    ax.tick_params(colors=_TEXT, labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor("#444455")


def _save(fig, filename):
    out = os.path.join(os.path.dirname(__file__), "..", "results", "plots", filename)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=_GRID)
    print(f"  Saved → {os.path.abspath(out)}")


def run(save: bool = True, n_bits: int = N_BITS) -> plt.Figure:
    """BER vs Eb/N0 over AWGN: simulation (dots) against theory (lines)."""
    fig, ax = plt.subplots(figsize=(9, 6), facecolor=_GRID)
    ax.set_facecolor(_GRID)

    eb_theory = np.linspace(SNR_RANGE[0], SNR_RANGE[-1], 300)

    for name in _SCHEMES:
        color = COLORS[name]

        ax.semilogy(eb_theory, theory_awgn(name, eb_theory), "-", color=color,
                    linewidth=1.8, alpha=0.55, label=f"{name} – theory")

        print(f"  Simulating {name} (AWGN) …", flush=True)
        sim_ber = simulate_ber(name, SNR_RANGE, n_bits, channel="awgn")
        ax.semilogy(SNR_RANGE, sim_ber, "o", color=color, markersize=5,
                    markeredgewidth=0.5, markeredgecolor="white",
                    label=f"{name} – simulation")

    _style_axes(ax, "BER vs $E_b/N_0$  –  AWGN Channel",
                (SNR_RANGE[0], SNR_RANGE[-1]), (BER_FLOOR, 1.0))
    ax.legend(fontsize=8.5, facecolor="#1A1A2E", labelcolor=_TEXT,
              framealpha=0.85, ncol=2, loc="upper right")

    plt.tight_layout()
    if save:
        _save(fig, "ber_vs_snr.png")
    return fig


def run_rayleigh(save: bool = True, n_bits: int = N_BITS_RAY) -> plt.Figure:
    """
    AWGN (dashed) vs flat Rayleigh fading (solid) for every scheme.
    Lines are theory, markers are Monte-Carlo simulation.
    """
    fig, ax = plt.subplots(figsize=(9.5, 6.2), facecolor=_GRID)
    ax.set_facecolor(_GRID)

    eb_theory = np.linspace(SNR_RANGE_RAY[0], SNR_RANGE_RAY[-1], 400)

    for name in _SCHEMES:
        color = COLORS[name]

        ax.semilogy(eb_theory, theory_awgn(name, eb_theory), "--", color=color,
                    linewidth=1.4, alpha=0.7)
        ax.semilogy(eb_theory, theory_rayleigh(name, eb_theory), "-", color=color,
                    linewidth=2.0, alpha=0.85)

        print(f"  Simulating {name} (AWGN) …", flush=True)
        sim_awgn = simulate_ber(name, SNR_RANGE_RAY, n_bits, channel="awgn")
        print(f"  Simulating {name} (Rayleigh) …", flush=True)
        sim_ray = simulate_ber(name, SNR_RANGE_RAY, n_bits, channel="rayleigh")

        ax.semilogy(SNR_RANGE_RAY, sim_awgn, "o", color=color, markersize=5,
                    markeredgewidth=0.5, markeredgecolor="white")
        ax.semilogy(SNR_RANGE_RAY, sim_ray, "s", color=color, markersize=5,
                    markeredgewidth=0.5, markeredgecolor="white")

    _style_axes(ax, "BER vs $E_b/N_0$  –  AWGN (dashed) vs Rayleigh fading (solid)",
                (SNR_RANGE_RAY[0], SNR_RANGE_RAY[-1]), (BER_FLOOR, 1.0))

    # Legend: colour = scheme, line style/marker = channel
    from matplotlib.lines import Line2D
    handles = [Line2D([0], [0], color=COLORS[n], lw=2.5, label=n) for n in _SCHEMES]
    handles += [
        Line2D([0], [0], color="#BBBBBB", ls="--", label="AWGN – theory"),
        Line2D([0], [0], color="#BBBBBB", ls="-",  label="Rayleigh – theory"),
        Line2D([0], [0], color="#BBBBBB", marker="o", ls="", label="AWGN – simulation"),
        Line2D([0], [0], color="#BBBBBB", marker="s", ls="", label="Rayleigh – simulation"),
    ]
    ax.legend(handles=handles, fontsize=8.5, facecolor="#1A1A2E", labelcolor=_TEXT,
              framealpha=0.85, ncol=2, loc="lower left")

    plt.tight_layout()
    if save:
        _save(fig, "ber_rayleigh.png")
    return fig


if __name__ == "__main__":
    print("Running BER vs SNR simulation (AWGN) …")
    run()
    print("Running BER vs SNR simulation (AWGN vs Rayleigh) …")
    run_rayleigh()
    print("Done.")
