"""
demodulation/qam_demod.py
-------------------------
M-QAM minimum-distance (hard-decision) detector.

For each received symbol the nearest constellation point is found via
a vectorised exhaustive search over the pre-built symbol table (fast for M ≤ 256).
"""

import numpy as np
from src.modulation.qam import _build_qam_map, _MAP_CACHE


def qam_demod(rx: np.ndarray, M: int = 16) -> np.ndarray:
    """
    Hard-decision M-QAM detector.

    Parameters
    ----------
    rx : np.ndarray, shape (N,), dtype complex – Received symbols.
    M  : int – Constellation order (must match the modulator).

    Returns
    -------
    bits : np.ndarray, shape (N * log2(M),), dtype int
    """
    if M not in _MAP_CACHE:
        _MAP_CACHE[M] = _build_qam_map(M)
    mapping = _MAP_CACHE[M]

    bit_labels = list(mapping.keys())          # list of bit-tuples
    constellation = np.array(list(mapping.values()))  # complex array

    labels = np.array(bit_labels, dtype=int)       # (M, k)
    rx = np.asarray(rx).ravel()

    # Squared distance from each received symbol to every constellation point,
    # processed in blocks so the (N x M) matrix never gets too large.
    nearest = np.empty(rx.size, dtype=int)
    block = 20_000
    for start in range(0, rx.size, block):
        chunk = rx[start:start + block]
        d2 = np.abs(chunk[:, None] - constellation[None, :]) ** 2
        nearest[start:start + block] = np.argmin(d2, axis=1)

    return labels[nearest].reshape(-1)
