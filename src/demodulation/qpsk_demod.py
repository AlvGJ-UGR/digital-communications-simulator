"""
demodulation/qpsk_demod.py
--------------------------
QPSK maximum-likelihood (hard-decision) detector.

Gray-code decision regions (matching the qpsk_mod mapping):
    Re{r} ≥ 0, Im{r} ≥ 0  →  00
    Re{r} <  0, Im{r} ≥ 0  →  01
    Re{r} <  0, Im{r} <  0  →  11
    Re{r} ≥ 0, Im{r} <  0  →  10

The FIRST bit of each pair is set by the sign of Im{r} and the SECOND bit by
the sign of Re{r}, exactly as in the modulator's mapping table.
"""

import numpy as np


def qpsk_demod(rx: np.ndarray) -> np.ndarray:
    """
    Hard-decision QPSK detector. Returns a flat bit array.

    Parameters
    ----------
    rx : np.ndarray, shape (N,), dtype complex – Received symbols.

    Returns
    -------
    bits : np.ndarray, shape (2N,), dtype int
    """
    first_bit  = (np.imag(rx) < 0).astype(int)   # sign of Im{r}
    second_bit = (np.real(rx) < 0).astype(int)   # sign of Re{r}
    return np.column_stack([first_bit, second_bit]).flatten()
