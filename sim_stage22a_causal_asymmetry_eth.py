#!/usr/bin/env python3
"""
Stage 22A (Thesis): Shared-Medium Causal Asymmetry, Light-Cone Leakage,
and FDT-ETH O(1/L) Permanent Thermal Drift.

Verifies:
  Exp 1: XX polarized vacuum exact closed-form two-tier light-cone leakage
         (Sigma_{1->2} = sin^4(theta)|G|^2, A_caus = 0.5*sin^4(theta)|G|^2,
          D_nf(pi/2) = 0.5|G| + 0.25|G|^2).
  Exp 2: beta=0 FDT redline & beta>0 charge-wake vs thermal-wake split
         (L=8 OBC chaotic XXZ, spin vs bond couplings).
  Exp 3: U(1)-blocked exact finite-size scaling (L=6,8,10,12 PBC chaotic XXZ),
         infinite-time diagonal ensemble A_diag vs ETH A_ETH vs zero-parameter
         FDT linear response A_lin = K(beta)/L, long-time fluctuation contrast
         against integrable XX and XXX chains, and OBC boundary comparison.

Kill Criteria (KC-22A, 5 locked gates):
  1. kc_22a_xx_analytic_closed_form
  2. kc_22a_reverse_causality_zero
  3. kc_22a_beta0_fdt_redline
  4. kc_22a_eth_1_over_L_scaling
  5. kc_22a_chaotic_vs_integrable_fluct
"""

from __future__ import annotations

import json
import math
import pathlib
import sys
import time
from typing import Dict, List, Tuple

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq


# ---------------------------------------------------------------------------
# Basic linear algebra & quantum information utilities
# ---------------------------------------------------------------------------

def trace_distance(rho: np.ndarray, sigma: np.ndarray) -> float:
    """Exact trace distance 0.5 * ||rho - sigma||_1 for Hermitian matrices."""
    diff = rho - sigma
    diff = 0.5 * (diff + diff.conj().T)
    vals = np.linalg.eigvalsh(diff)
    return float(0.5 * np.sum(np.abs(vals)))


def partial_trace_4x4_from_16x16(J12: np.ndarray, keep: int) -> np.ndarray:
    """
    J12 has tensor layout (A1, S1, A2, S2) with dims (2,2,2,2) -> (4, 4) bipartition.
    keep == 1 returns Tr_{A2,S2}(J12); keep == 2 returns Tr_{A1,S1}(J12).
    """
    t = J12.reshape(4, 4, 4, 4)
    if keep == 1:
        return np.einsum("ijik->jk", t.transpose(1, 0, 3, 2))
    elif keep == 2:
        return np.einsum("ijik->jk", t)
    raise ValueError("keep must be 1 or 2")


def choi_observables_16x16(J12: np.ndarray) -> Dict[str, float]:
    """Compute D_nf, A_caus, Sigma_{1->2}, Sigma_{2->1} from normalized 16x16 Choi state."""
    J12_h = 0.5 * (J12 + J12.conj().T)
    # Reshape to (4_obs1, 4_obs2, 4_obs1, 4_obs2)
    T4 = J12_h.reshape(4, 4, 4, 4)
    J1 = np.einsum("abcb->ac", T4)
    J2 = np.einsum("abac->bc", T4)

    D_nf = trace_distance(J12_h, np.kron(J1, J2))
    A_caus = trace_distance(J2, J1)

    # Conditioned on input |s>_1: project A1 onto |s><s| (A1 is slow index of 4=(A1,S1))
    # Index 0,1 correspond to A1=0; index 2,3 correspond to A1=1.
    T_full = J12_h.reshape(2, 2, 4, 2, 2, 4)  # (A1, S1, obs2, A1', S1', obs2')
    J2_0 = 2.0 * np.einsum("sxsy->xy", T_full[0, :, :, 0, :, :])
    J2_1 = 2.0 * np.einsum("sxsy->xy", T_full[1, :, :, 1, :, :])
    Sigma_12 = trace_distance(J2_0, J2_1)

    # Reverse causality: conditioned on input |s>_2 (project A2 onto |s><s|)
    T_rev = J12_h.reshape(4, 2, 2, 4, 2, 2)  # (obs1, A2, S2, obs1', A2', S2')
    J1_0 = 2.0 * np.einsum("xsys->xy", T_rev[:, 0, :, :, 0, :])
    J1_1 = 2.0 * np.einsum("xsys->xy", T_rev[:, 1, :, :, 1, :])
    Sigma_21 = trace_distance(J1_0, J1_1)

    return {
        "D_nf": D_nf,
        "A_caus": A_caus,
        "Sigma_12": Sigma_12,
        "Sigma_21": Sigma_21,
    }


def choi_observables_bond_4x4(J4: np.ndarray) -> Dict[str, float]:
    """
    For pure-dephasing bond coupling, J12 is supported on {|00>,|11>}_1 x {|00>,|11>}_2.
    J4 has basis ordering (s1, s2) in {(0,0), (0,1), (1,0), (1,1)}.
    All trace distances are strictly identical to the embedded 16x16 Choi state.
    """
    J4_h = 0.5 * (J4 + J4.conj().T)
    T = J4_h.reshape(2, 2, 2, 2)  # (s1, s2, s1', s2')
    J1 = np.einsum("abcb->ac", T)
    J2 = np.einsum("abac->bc", T)

    D_nf = trace_distance(J4_h, np.kron(J1, J2))
    A_caus = trace_distance(J2, J1)

    J2_0 = 2.0 * T[0, :, 0, :]
    J2_1 = 2.0 * T[1, :, 1, :]
    Sigma_12 = trace_distance(J2_0, J2_1)

    J1_0 = 2.0 * T[:, 0, :, 0]
    J1_1 = 2.0 * T[:, 1, :, 1]
    Sigma_21 = trace_distance(J1_0, J1_1)

    return {
        "D_nf": D_nf,
        "A_caus": A_caus,
        "Sigma_12": Sigma_12,
        "Sigma_21": Sigma_21,
    }


# ---------------------------------------------------------------------------
# U(1)-conserving 1D Spin-Chain Builder (OBC / PBC)
# ---------------------------------------------------------------------------

def build_u1_sectors(L: int) -> List[np.ndarray]:
    """Group computational basis states 0..2^L-1 by number of |1> bits (n_ones = 0..L)."""
    states = np.arange(1 << L, dtype=np.int32)
    pop = np.zeros(1 << L, dtype=np.int32)
    for j in range(L):
        pop += (states >> j) & 1
    return [states[pop == n] for n in range(L + 1)]


def build_sector_hamiltonian(
    L: int,
    sector_states: np.ndarray,
    J: float = 1.0,
    Delta_z: float = 0.8,
    Delta_2: float = 0.4,
    h_z: float = 0.0,
    pbc: bool = False,
) -> np.ndarray:
    """
    Exact Hamiltonian block in a fixed U(1) sector.
    Convention: bit j is (state >> (L - 1 - j)) & 1; 0 -> |0> (z=+1), 1 -> |1> (z=-1).
    """
    dim = len(sector_states)
    H = np.zeros((dim, dim), dtype=np.float64)
    if dim == 0:
        return H

    # Lookup map from basis integer to index in sector
    idx_map = np.full(1 << L, -1, dtype=np.int32)
    idx_map[sector_states] = np.arange(dim, dtype=np.int32)

    # Diagonal Ising + field terms
    bits = np.empty((L, dim), dtype=np.int8)
    for j in range(L):
        bits[j] = (sector_states >> (L - 1 - j)) & 1
    z = 1.0 - 2.0 * bits.astype(np.float64)

    diag = np.zeros(dim, dtype=np.float64)
    if h_z != 0.0:
        diag += h_z * np.sum(z, axis=0)

    n_nn = L if pbc else L - 1
    if Delta_z != 0.0:
        for j in range(n_nn):
            k = (j + 1) % L
            diag += (Delta_z * J) * z[j] * z[k]

    n_nnn = L if pbc else max(0, L - 2)
    if Delta_2 != 0.0:
        for j in range(n_nnn):
            k = (j + 2) % L
            diag += (Delta_2 * J) * z[j] * z[k]

    np.fill_diagonal(H, diag)

    # Off-diagonal nearest-neighbor hopping: J (sigma_j^+ sigma_k^- + h.c.)
    for j in range(n_nn):
        k = (j + 1) % L
        mask = (1 << (L - 1 - j)) | (1 << (L - 1 - k))
        diff = bits[j] != bits[k]
        src_idx = np.nonzero(diff)[0]
        if len(src_idx) > 0:
            flipped = sector_states[src_idx] ^ mask
            dst_idx = idx_map[flipped]
            H[dst_idx, src_idx] += J

    return H


def build_bond_operator_in_sector(
    L: int,
    sector_states: np.ndarray,
    x: int,
    pbc: bool = False,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Build B_x = sigma_x^+ sigma_{x+1}^- + h.c. and P_even(x) = 0.5*(I + Z_x Z_{x+1})
    within a fixed U(1) sector.
    """
    dim = len(sector_states)
    B = np.zeros((dim, dim), dtype=np.float64)
    y = (x + 1) % L if pbc else x + 1

    idx_map = np.full(1 << L, -1, dtype=np.int32)
    idx_map[sector_states] = np.arange(dim, dtype=np.int32)

    bx = (sector_states >> (L - 1 - x)) & 1
    by = (sector_states >> (L - 1 - y)) & 1
    p_even_diag = (bx == by).astype(np.float64)

    mask = (1 << (L - 1 - x)) | (1 << (L - 1 - y))
    diff = np.nonzero(bx != by)[0]
    if len(diff) > 0:
        flipped = sector_states[diff] ^ mask
        dst = idx_map[flipped]
        B[dst, diff] = 1.0

    return B, np.diag(p_even_diag)


def diagonalize_u1_chain(
    L: int,
    J: float = 1.0,
    Delta_z: float = 0.8,
    Delta_2: float = 0.4,
    h_z: float = 0.0,
    pbc: bool = False,
) -> List[Dict]:
    """Diagonalize H_M across all U(1) sectors."""
    sectors = build_u1_sectors(L)
    blocks = []
    for n, states in enumerate(sectors):
        H = build_sector_hamiltonian(L, states, J=J, Delta_z=Delta_z, Delta_2=Delta_2, h_z=h_z, pbc=pbc)
        evals, evecs = np.linalg.eigh(H)
        blocks.append({
            "n": n,
            "states": states,
            "evals": evals,
            "evecs": evecs,
        })
    return blocks


def thermal_weights_from_blocks(blocks: List[Dict], beta: float) -> Tuple[List[np.ndarray], float]:
    """Return normalized Boltzmann weights per sector and log(Z)."""
    all_e = np.concatenate([b["evals"] for b in blocks])
    e0 = float(np.min(all_e))
    if beta == 0.0:
        d = len(all_e)
        return [np.full(len(b["evals"]), 1.0 / d, dtype=np.float64) for b in blocks], math.log(d)
    w_raw = [np.exp(-beta * (b["evals"] - e0)) for b in blocks]
    Z_shift = float(sum(np.sum(w) for w in w_raw))
    weights = [w / Z_shift for w in w_raw]
    return weights, math.log(Z_shift) - beta * e0


# ---------------------------------------------------------------------------
# Fast exact bond-coupling Choi evolution (supports L up to 12)
# ---------------------------------------------------------------------------

def bond_unitary_in_sector(B: np.ndarray, P_even: np.ndarray, theta: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Returns W0 = exp(-i*theta*B), W1 = exp(+i*theta*B), U_eff = exp(-2i*theta*B).
    Using exact identity exp(-i*alpha*B) = P_even + cos(alpha)*P_odd - i*sin(alpha)*B.
    """
    P_odd = np.eye(len(B)) - P_even
    W0 = P_even + math.cos(theta) * P_odd - 1j * math.sin(theta) * B
    W1 = P_even + math.cos(theta) * P_odd + 1j * math.sin(theta) * B
    U_eff = P_even + math.cos(2.0 * theta) * P_odd - 1j * math.sin(2.0 * theta) * B
    return W0, W1, U_eff


def run_bond_choi_trajectory(
    blocks: List[Dict],
    L: int,
    x1: int,
    x2: int,
    theta: float,
    beta: float,
    dts: np.ndarray,
    pbc: bool = False,
) -> List[Dict[str, float]]:
    """
    Exact U(1)-blocked computation of 4x4 bond Choi state across all dts.
    """
    weights, _ = thermal_weights_from_blocks(blocks, beta)

    # Precompute eigenbasis matrices per sector
    sector_data = []
    for b, p in zip(blocks, weights):
        V = b["evecs"]
        evals = b["evals"]
        B1, Pe1 = build_bond_operator_in_sector(L, b["states"], x1, pbc=pbc)
        B2, Pe2 = build_bond_operator_in_sector(L, b["states"], x2, pbc=pbc)
        W1_0, W1_1, _ = bond_unitary_in_sector(B1, Pe1, theta)
        _, _, U2_eff = bond_unitary_in_sector(B2, Pe2, theta)

        # Transform into energy eigenbasis
        W1_0_e = V.T @ W1_0 @ V
        W1_1_e = V.T @ W1_1 @ V
        U2_e = V.T @ U2_eff @ V  # K2^{(0,1)} = W2_1^dag W2_0 = U_eff(x2)
        U2_ed = U2_e.conj().T    # K2^{(1,0)} = U_eff(x2)^dag

        # M1^{(s1, s1')} = W1_{s1} diag(p) W1_{s1'}^dag
        M00 = (W1_0_e * p[None, :]) @ W1_0_e.conj().T
        M11 = (W1_1_e * p[None, :]) @ W1_1_e.conj().T
        M01 = (W1_0_e * p[None, :]) @ W1_1_e.conj().T
        M10 = M01.conj().T

        # Precompute energy differences E_a - E_b
        dE = evals[:, None] - evals[None, :]
        # Transpose K2 so Tr(K2 * (phase * M1)) = sum(K2.T * phase * M1)
        sector_data.append((dE, M00, M11, M01, M10, U2_e.T, U2_ed.T))

    results = []
    for dt in dts:
        J4 = np.zeros((4, 4), dtype=np.complex128)
        # Diagonal in s2 (K2 = I): trace is time-independent!
        # Still compute directly from M traces for exactness
        for dE, M00, M11, M01, M10, U2T, U2dT in sector_data:
            phase = np.exp(-1j * dE * dt)
            # s2 == s2' -> K2 = I -> Tr(phase * M) = Tr(M)
            tr00 = np.trace(M00)
            tr11 = np.trace(M11)
            tr01 = np.trace(M01)
            tr10 = np.trace(M10)

            J4[0, 0] += tr00
            J4[1, 1] += tr00
            J4[2, 2] += tr11
            J4[3, 3] += tr11
            J4[0, 2] += tr01
            J4[1, 3] += tr01
            J4[2, 0] += tr10
            J4[3, 1] += tr10

            # s2 = 0, s2' = 1 -> K2 = U2_eff
            J4[0, 1] += np.sum(U2T * phase * M00)
            J4[2, 3] += np.sum(U2T * phase * M11)
            J4[0, 3] += np.sum(U2T * phase * M01)
            J4[2, 1] += np.sum(U2T * phase * M10)

            # s2 = 1, s2' = 0 -> K2 = U2_eff^dag
            J4[1, 0] += np.sum(U2dT * phase * M00)
            J4[3, 2] += np.sum(U2dT * phase * M11)
            J4[1, 2] += np.sum(U2dT * phase * M01)
            J4[3, 0] += np.sum(U2dT * phase * M10)

        J4 *= 0.25
        obs = choi_observables_bond_4x4(J4)
        obs["dt"] = float(dt)
        results.append(obs)
    return results


# ---------------------------------------------------------------------------
# Exact full 16x16 spin-coupling Choi evolution (L=8, dim=256)
# ---------------------------------------------------------------------------

def build_full_hamiltonian_from_blocks(L: int, blocks: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
    """Assemble full 2^L eigenvalues and eigenvectors sorted by computational basis."""
    dim = 1 << L
    evals = np.empty(dim, dtype=np.float64)
    evecs = np.zeros((dim, dim), dtype=np.float64)
    offset = 0
    for b in blocks:
        d = len(b["states"])
        evals[offset:offset + d] = b["evals"]
        evecs[b["states"], offset:offset + d] = b["evecs"]
        offset += d
    return evals, evecs


def build_spin_kraus_ops(L: int, x: int, theta: float) -> Dict[Tuple[int, int], np.ndarray]:
    """
    Kraus-like operator blocks K^{(o, i)} on H_M for
    U_spin(theta) = exp[-i*theta*(sigma_S^+ sigma_x^- + sigma_S^- sigma_x^+)]:
      |0>_S |0>_x -> |0>_S |0>_x
      |1>_S |1>_x -> |1>_S |1>_x
      |0>_S |1>_x -> cos(theta)|0>_S |1>_x - i sin(theta)|1>_S |0>_x
      |1>_S |0>_x -> cos(theta)|1>_S |0>_x - i sin(theta)|0>_S |1>_x
    """
    dim = 1 << L
    states = np.arange(dim, dtype=np.int32)
    bx = (states >> (L - 1 - x)) & 1  # 0 -> |0>, 1 -> |1>
    bit_mask = 1 << (L - 1 - x)
    c, s = math.cos(theta), math.sin(theta)

    K00 = np.diag(np.where(bx == 0, 1.0, c).astype(np.complex128))
    K11 = np.diag(np.where(bx == 1, 1.0, c).astype(np.complex128))

    # K10 maps |1>_x -> |0>_x with -i sin(theta)
    K10 = np.zeros((dim, dim), dtype=np.complex128)
    idx1 = np.nonzero(bx == 1)[0]
    K10[idx1 ^ bit_mask, idx1] = -1j * s

    # K01 maps |0>_x -> |1>_x with -i sin(theta)
    K01 = np.zeros((dim, dim), dtype=np.complex128)
    idx0 = np.nonzero(bx == 0)[0]
    K01[idx0 ^ bit_mask, idx0] = -1j * s

    return {(0, 0): K00, (1, 1): K11, (1, 0): K10, (0, 1): K01}


def run_spin_choi_trajectory(
    L: int,
    evals: np.ndarray,
    evecs: np.ndarray,
    rho_M_eigen: np.ndarray,
    x1: int,
    x2: int,
    theta: float,
    dts: np.ndarray,
) -> List[Dict[str, float]]:
    """
    Exact 16x16 Choi state trajectory for spin-exchange coupling on arbitrary initial
    medium state rho_M_eigen (given in the eigenbasis of H_M).
    """
    K1_comp = build_spin_kraus_ops(L, x1, theta)
    K2_comp = build_spin_kraus_ops(L, x2, theta)

    # Transform Kraus ops to energy eigenbasis
    K1_e = {k: evecs.T @ M @ evecs for k, M in K1_comp.items()}
    K2_e = {k: evecs.T @ M @ evecs for k, M in K2_comp.items()}

    # Precompute M1[(i1,o1),(i1',o1')] = K1^{(o1,i1)} rho_M K1^{(o1',i1')dag}
    # Index 0..3 for (i,o): idx = 2*i + o
    pairs = [(0, 0), (0, 1), (1, 0), (1, 1)]  # (i, o)
    M1 = {}
    for a_idx, (i1, o1) in enumerate(pairs):
        A = K1_e[(o1, i1)] @ rho_M_eigen
        for b_idx, (i1p, o1p) in enumerate(pairs):
            if b_idx >= a_idx:
                mat = A @ K1_e[(o1p, i1p)].conj().T
                M1[(a_idx, b_idx)] = mat

    # Precompute R2[(i2,o2),(i2',o2')] = (K2^{(o2',i2')dag} K2^{(o2,i2)}).T
    R2T = {}
    for c_idx, (i2, o2) in enumerate(pairs):
        for d_idx, (i2p, o2p) in enumerate(pairs):
            R = K2_e[(o2p, i2p)].conj().T @ K2_e[(o2, i2)]
            R2T[(c_idx, d_idx)] = R.T

    # Flatten R2T into (16, dim*dim) for fast matrix contraction!
    dim = len(evals)
    R2_mat = np.empty((16, dim * dim), dtype=np.complex128)
    for c_idx in range(4):
        for d_idx in range(4):
            R2_mat[4 * c_idx + d_idx] = R2T[(c_idx, d_idx)].ravel()

    # Flatten M1 upper-triangle (10 entries) into (10, dim*dim)
    ab_keys = [(a, b) for a in range(4) for b in range(a, 4)]
    M1_mat = np.empty((len(ab_keys), dim * dim), dtype=np.complex128)
    for k_idx, key in enumerate(ab_keys):
        M1_mat[k_idx] = M1[key].ravel()

    dE = (evals[:, None] - evals[None, :]).ravel()

    results = []
    for dt in dts:
        phase = np.exp(-1j * dE * dt)
        # Contract: (10, N^2) * phase @ R2_mat.T -> (10, 16)
        C = (M1_mat * phase[None, :]) @ R2_mat.T
        J12 = np.zeros((16, 16), dtype=np.complex128)
        for k_idx, (a_idx, b_idx) in enumerate(ab_keys):
            row = C[k_idx].reshape(4, 4)
            J12[4 * a_idx:4 * a_idx + 4, 4 * b_idx:4 * b_idx + 4] = row
            if a_idx != b_idx:
                J12[4 * b_idx:4 * b_idx + 4, 4 * a_idx:4 * a_idx + 4] = row.conj().T
        J12 *= 0.25
        obs = choi_observables_16x16(J12)
        obs["dt"] = float(dt)
        results.append(obs)
    return results


# ---------------------------------------------------------------------------
# Exp 1: XX Polarized Vacuum Exact Analytic Benchmark
# ---------------------------------------------------------------------------

def run_exp1_xx_vacuum() -> Dict:
    L = 8
    x1, x2 = 1, 6
    dts = np.linspace(0.0, 4.0, 21)

    blocks = diagonalize_u1_chain(L, J=1.0, Delta_z=0.0, Delta_2=0.0, h_z=0.0, pbc=False)
    evals, evecs = build_full_hamiltonian_from_blocks(L, blocks)

    # Polarized vacuum |11111111> = state index (1<<L) - 1
    vac_vec = np.zeros(1 << L, dtype=np.complex128)
    vac_vec[(1 << L) - 1] = 1.0
    vac_e = evecs.T @ vac_vec
    rho_vac_e = np.outer(vac_e, vac_e.conj())

    # Single-particle tight-binding Green's function G_{x2, x1}(dt)
    h_sp = np.zeros((L, L), dtype=np.float64)
    for j in range(L - 1):
        h_sp[j, j + 1] = 1.0
        h_sp[j + 1, j] = 1.0
    G_abs = [float(abs(expm(-1j * h_sp * dt)[x2, x1])) for dt in dts]

    out = {"L": L, "x1": x1, "x2": x2, "d": x2 - x1, "dts": [float(t) for t in dts], "G_abs": G_abs, "thetas": {}}
    max_analytic_err = 0.0
    max_rev = 0.0

    for label, theta in [("pi_over_4", math.pi / 4.0), ("pi_over_2", math.pi / 2.0)]:
        traj = run_spin_choi_trajectory(L, evals, evecs, rho_vac_e, x1, x2, theta, dts)
        s4 = math.sin(theta) ** 4
        sig_ana = [s4 * (g ** 2) for g in G_abs]
        ac_ana = [0.5 * s4 * (g ** 2) for g in G_abs]

        err_sig = max(abs(r["Sigma_12"] - a) for r, a in zip(traj, sig_ana))
        err_ac = max(abs(r["A_caus"] - a) for r, a in zip(traj, ac_ana))
        max_analytic_err = max(max_analytic_err, err_sig, err_ac)
        max_rev = max(max_rev, max(r["Sigma_21"] for r in traj))

        entry = {
            "theta": theta,
            "D_nf": [r["D_nf"] for r in traj],
            "A_caus": [r["A_caus"] for r in traj],
            "Sigma_12": [r["Sigma_12"] for r in traj],
            "Sigma_21_max": max(r["Sigma_21"] for r in traj),
            "A_caus_analytic": ac_ana,
            "Sigma_12_analytic": sig_ana,
            "err_A_caus": err_ac,
            "err_Sigma_12": err_sig,
        }
        if label == "pi_over_2":
            dnf_ana = [0.5 * g + 0.25 * (g ** 2) for g in G_abs]
            err_dnf = max(abs(r["D_nf"] - a) for r, a in zip(traj, dnf_ana))
            max_analytic_err = max(max_analytic_err, err_dnf)
            entry["D_nf_analytic"] = dnf_ana
            entry["err_D_nf"] = err_dnf
        out["thetas"][label] = entry

    out["max_analytic_err"] = max_analytic_err
    out["max_reverse_causality"] = max_rev
    return out


# ---------------------------------------------------------------------------
# Exp 2: beta=0 FDT Redline & beta>0 Charge vs Thermal Wake Split
# ---------------------------------------------------------------------------

def run_exp2_fdt_and_wakes() -> Dict:
    L = 8
    dts = np.linspace(0.0, 10.0, 41)
    theta = math.pi / 4.0

    # Chaotic XXZ OBC with h_z=0 and h_z=0.8
    blocks_hz0 = diagonalize_u1_chain(L, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=False)
    evals_0, evecs_0 = build_full_hamiltonian_from_blocks(L, blocks_hz0)

    blocks_hz08 = diagonalize_u1_chain(L, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.8, pbc=False)
    evals_08, evecs_08 = build_full_hamiltonian_from_blocks(L, blocks_hz08)

    def thermal_diag_full(evals: np.ndarray, beta: float) -> np.ndarray:
        if beta == 0.0:
            return np.diag(np.full(len(evals), 1.0 / len(evals), dtype=np.complex128))
        e0 = np.min(evals)
        w = np.exp(-beta * (evals - e0))
        w /= np.sum(w)
        return np.diag(w.astype(np.complex128))

    configs = {}

    # 1. spin, beta=0, hz=0
    traj = run_spin_choi_trajectory(L, evals_0, evecs_0, thermal_diag_full(evals_0, 0.0), 1, 6, theta, dts)
    configs["spin_beta0_hz0"] = traj

    # 2. spin, beta=1.2, hz=0 (spin-flip symmetry shields A_caus == 0)
    traj = run_spin_choi_trajectory(L, evals_0, evecs_0, thermal_diag_full(evals_0, 1.2), 1, 6, theta, dts)
    configs["spin_beta1p2_hz0"] = traj

    # 3. spin, beta=1.2, hz=0.8 (charge wake opens A_caus > 0)
    traj = run_spin_choi_trajectory(L, evals_08, evecs_08, thermal_diag_full(evals_08, 1.2), 1, 6, theta, dts)
    configs["spin_beta1p2_hz0p8"] = traj

    # 4. bond, beta=0, hz=0 (FDT redline: A_caus == 0, Sigma_12 == 0, D_nf > 0)
    traj = run_bond_choi_trajectory(blocks_hz0, L, 1, 5, theta, 0.0, dts, pbc=False)
    configs["bond_beta0_hz0"] = traj

    # 5. bond, beta=1.2, hz=0 (pure thermal wake opens both A_caus > 0 & Sigma_12 > 0)
    traj = run_bond_choi_trajectory(blocks_hz0, L, 1, 5, theta, 1.2, dts, pbc=False)
    configs["bond_beta1p2_hz0"] = traj

    summary = {}
    max_rev = 0.0
    for name, tr in configs.items():
        m_rev = max(r["Sigma_21"] for r in tr)
        max_rev = max(max_rev, m_rev)
        summary[name] = {
            "D_nf": [r["D_nf"] for r in tr],
            "A_caus": [r["A_caus"] for r in tr],
            "Sigma_12": [r["Sigma_12"] for r in tr],
            "max_D_nf": max(r["D_nf"] for r in tr),
            "max_A_caus": max(r["A_caus"] for r in tr),
            "max_Sigma_12": max(r["Sigma_12"] for r in tr),
            "max_Sigma_21": m_rev,
        }

    return {
        "L": L,
        "Delta_z": 0.8,
        "Delta_2": 0.4,
        "theta": theta,
        "dts": [float(t) for t in dts],
        "configs": summary,
        "max_reverse_causality": max_rev,
    }


# ---------------------------------------------------------------------------
# Exp 3: U(1)-Blocked Exact Finite-Size Scaling (L=6,8,10,12) & Chaos vs Integrable
# ---------------------------------------------------------------------------

def exact_eth_and_diagonal_ensemble(
    blocks: List[Dict],
    L: int,
    x1: int,
    x2: int,
    theta: float,
    beta: float,
    pbc: bool = True,
    deg_tol: float = 1e-10,
) -> Dict[str, float]:
    """
    Compute exact infinite-time diagonal ensemble A_diag (preserving exact degenerate
    subspaces so result is 100% basis-independent), ETH prediction A_ETH, and
    zero-parameter FDT linear-response formula A_lin = K(beta)/L.
    """
    weights, _ = thermal_weights_from_blocks(blocks, beta)

    E_eq = 0.0
    E_sq = 0.0
    E_post = 0.0
    u_eq_x1 = 0.0j
    u_eq_x2 = 0.0j
    u_diag_x2 = 0.0j
    uH_x2 = 0.0j

    # Store diagonal expectations of U_eff(x2) in eigenbasis for ETH root-finding
    u_x2_diag_per_block = []

    for b, p in zip(blocks, weights):
        V = b["evecs"]
        evals = b["evals"]
        B1, Pe1 = build_bond_operator_in_sector(L, b["states"], x1, pbc=pbc)
        B2, Pe2 = build_bond_operator_in_sector(L, b["states"], x2, pbc=pbc)
        W1_0, W1_1, U1_eff = bond_unitary_in_sector(B1, Pe1, theta)
        _, _, U2_eff = bond_unitary_in_sector(B2, Pe2, theta)

        W1_0_e = V.T @ W1_0 @ V
        W1_1_e = V.T @ W1_1 @ V
        U1_e = V.T @ U1_eff @ V
        U2_e = V.T @ U2_eff @ V

        # Unconditional post-O1 medium density matrix in eigenbasis
        rho_post = 0.5 * (
            (W1_0_e * p[None, :]) @ W1_0_e.conj().T
            + (W1_1_e * p[None, :]) @ W1_1_e.conj().T
        )

        # Equilibrium quantities
        E_eq += float(np.sum(p * evals))
        E_sq += float(np.sum(p * (evals ** 2)))
        E_post += float(np.real(np.sum(np.diag(rho_post) * evals)))

        u1_diag = np.diag(U1_e)
        u2_diag = np.diag(U2_e)
        u_x2_diag_per_block.append(u2_diag)

        u_eq_x1 += complex(np.sum(p * u1_diag))
        u_eq_x2 += complex(np.sum(p * u2_diag))
        uH_x2 += complex(np.sum(p * u2_diag * evals))

        # Exact infinite-time average: retain all matrix elements with |E_a - E_b| <= deg_tol
        deg_mask = np.abs(evals[:, None] - evals[None, :]) <= deg_tol
        # Tr(U2_e @ rho_bar) = sum_{a,b in deg} U2_e[b,a] * rho_post[a,b]
        u_diag_x2 += complex(np.sum(U2_e.T[deg_mask] * rho_post[deg_mask]))

    dE_O1 = E_post - E_eq
    var_H = E_sq - E_eq ** 2
    cov_uH = uH_x2 - u_eq_x2 * E_eq

    # Note: for inversion-symmetric x1, x2, u_eq_x1 == u_eq_x2 identically
    A_diag = 0.5 * abs(u_diag_x2 - u_eq_x1)
    A_lin = 0.5 * dE_O1 * abs(cov_uH) / var_H

    # Solve E_eq(beta_eff) = E_post for exact ETH thermal prediction
    all_e = np.concatenate([b["evals"] for b in blocks])
    all_u2 = np.concatenate(u_x2_diag_per_block)
    e0 = float(np.min(all_e))

    def energy_at_beta(b_val: float) -> float:
        w = np.exp(-b_val * (all_e - e0))
        w /= np.sum(w)
        return float(np.sum(w * all_e))

    beta_eff = brentq(lambda bv: energy_at_beta(bv) - E_post, -5.0, max(beta + 2.0, 5.0), xtol=1e-13)
    w_eff = np.exp(-beta_eff * (all_e - e0))
    w_eff /= np.sum(w_eff)
    u_eth_x2 = complex(np.sum(w_eff * all_u2))
    A_ETH = 0.5 * abs(u_eth_x2 - u_eq_x1)

    return {
        "L": L,
        "beta": beta,
        "beta_eff": float(beta_eff),
        "delta_beta": float(beta_eff - beta),
        "E_eq": float(E_eq),
        "Delta_E_O1": float(dE_O1),
        "Var_H": float(var_H),
        "abs_Cov_Ueff_H": float(abs(cov_uH)),
        "A_diag": float(A_diag),
        "A_ETH": float(A_ETH),
        "A_lin": float(A_lin),
        "K_beta": float(L * A_lin),
        "rel_err_diag_vs_ETH": float(abs(A_diag / A_ETH - 1.0)) if A_ETH > 0 else 0.0,
        "rel_err_diag_vs_lin": float(abs(A_diag / A_lin - 1.0)) if A_lin > 0 else 0.0,
    }


def run_exp3_finite_size_scaling() -> Dict:
    theta = math.pi / 4.0
    Ls_all = [6, 8, 10, 12]
    Ls_rt = [6, 8, 10]
    dts_long = np.linspace(30.0, 90.0, 25)

    pbc_chaotic = {}
    for beta in [0.8, 1.2]:
        bkey = f"beta_{beta:.1f}".replace(".", "p")
        pbc_chaotic[bkey] = {"beta": beta, "by_L": {}}

    obc_chaotic = {"beta": 1.2, "by_L": {}}
    max_rev = 0.0

    # Diagonalize chaotic PBC & OBC once per L
    for L in Ls_all:
        t0 = time.perf_counter()
        blocks_pbc = diagonalize_u1_chain(L, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=True)
        x1, x2 = 0, L // 2

        for beta in [0.8, 1.2]:
            bkey = f"beta_{beta:.1f}".replace(".", "p")
            rec = exact_eth_and_diagonal_ensemble(blocks_pbc, L, x1, x2, theta, beta, pbc=True)
            if L in Ls_rt:
                traj = run_bond_choi_trajectory(blocks_pbc, L, x1, x2, theta, beta, dts_long, pbc=True)
                A_vals = np.array([r["A_caus"] for r in traj], dtype=np.float64)
                max_rev = max(max_rev, max(r["Sigma_21"] for r in traj))
                mean_A = float(np.mean(A_vals))
                std_A = float(np.std(A_vals, ddof=0))
                rec["rt_mean_A"] = mean_A
                rec["rt_std_A"] = std_A
                rec["rt_rel_fluct"] = float(std_A / mean_A) if mean_A > 0 else 0.0
                rec["rt_rel_err_vs_diag"] = float(abs(mean_A / rec["A_diag"] - 1.0)) if rec["A_diag"] > 0 else 0.0
                rec["rt_A_series"] = [float(v) for v in A_vals]
            pbc_chaotic[bkey]["by_L"][str(L)] = rec

        # OBC end-wall comparison at beta=1.2 (inversion-symmetric bonds x1=1, x2=L-3)
        blocks_obc = diagonalize_u1_chain(L, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=False)
        obc_rec = exact_eth_and_diagonal_ensemble(blocks_obc, L, 1, L - 3, theta, 1.2, pbc=False)
        obc_chaotic["by_L"][str(L)] = obc_rec
        print(f"  [Exp 3] L={L:2d} chaotic PBC+OBC done in {time.perf_counter()-t0:.2f}s "
              f"(beta=1.2 A_diag={pbc_chaotic['beta_1p2']['by_L'][str(L)]['A_diag']:.6f}, "
              f"A_ETH={pbc_chaotic['beta_1p2']['by_L'][str(L)]['A_ETH']:.6f}, "
              f"A_lin={pbc_chaotic['beta_1p2']['by_L'][str(L)]['A_lin']:.6f})", flush=True)

    # Fit power-law exponents alpha_diag on L in {8, 10, 12}
    L_fit = np.array([8.0, 10.0, 12.0])
    for bkey in pbc_chaotic:
        A_fit = np.array([pbc_chaotic[bkey]["by_L"][str(int(Lv))]["A_diag"] for Lv in L_fit])
        slope, intercept = np.polyfit(np.log(L_fit), np.log(A_fit), 1)
        pbc_chaotic[bkey]["alpha_diag_8_10_12"] = float(slope)
        pbc_chaotic[bkey]["prefactor_8_10_12"] = float(math.exp(intercept))

    # Integrable contrasts at beta=1.2 on PBC (L=6,8,10, real-time dts_long)
    integrable = {}
    for model_name, dz, d2 in [("XX", 0.0, 0.0), ("XXX", 1.0, 0.0)]:
        integrable[model_name] = {"Delta_z": dz, "Delta_2": d2, "beta": 1.2, "by_L": {}}
        for L in Ls_rt:
            blocks_int = diagonalize_u1_chain(L, J=1.0, Delta_z=dz, Delta_2=d2, h_z=0.0, pbc=True)
            x1, x2 = 0, L // 2
            rec = exact_eth_and_diagonal_ensemble(blocks_int, L, x1, x2, theta, 1.2, pbc=True)
            traj = run_bond_choi_trajectory(blocks_int, L, x1, x2, theta, 1.2, dts_long, pbc=True)
            A_vals = np.array([r["A_caus"] for r in traj], dtype=np.float64)
            max_rev = max(max_rev, max(r["Sigma_21"] for r in traj))
            mean_A = float(np.mean(A_vals))
            std_A = float(np.std(A_vals, ddof=0))
            rec["rt_mean_A"] = mean_A
            rec["rt_std_A"] = std_A
            rec["rt_rel_fluct"] = float(std_A / mean_A) if mean_A > 0 else 0.0
            rec["rt_rel_err_vs_diag"] = float(abs(mean_A / rec["A_diag"] - 1.0)) if rec["A_diag"] > 0 else 0.0
            rec["rt_A_series"] = [float(v) for v in A_vals]
            integrable[model_name]["by_L"][str(L)] = rec
        print(f"  [Exp 3] Integrable {model_name} (L=10, beta=1.2) rel_fluct="
              f"{integrable[model_name]['by_L']['10']['rt_rel_fluct']:.4f}", flush=True)

    return {
        "Ls_all": Ls_all,
        "Ls_rt": Ls_rt,
        "dts_long": [float(t) for t in dts_long],
        "pbc_chaotic": pbc_chaotic,
        "obc_chaotic": obc_chaotic,
        "pbc_integrable": integrable,
        "max_reverse_causality": max_rev,
    }


# ---------------------------------------------------------------------------
# Main driver & Kill Criteria audit
# ---------------------------------------------------------------------------

def main() -> int:
    t_start = time.perf_counter()
    print("=== Stage 22A: Shared-Medium Causal Asymmetry & FDT-ETH 1/L Drift ===", flush=True)

    print("[1/3] Running Exp 1: XX polarized vacuum analytic benchmark...", flush=True)
    exp1 = run_exp1_xx_vacuum()
    print(f"  max_analytic_err = {exp1['max_analytic_err']:.3e}, max_rev = {exp1['max_reverse_causality']:.3e}", flush=True)

    print("[2/3] Running Exp 2: beta=0 FDT redline & beta>0 dual-wake split...", flush=True)
    exp2 = run_exp2_fdt_and_wakes()
    c2 = exp2["configs"]
    print(f"  beta=0 spin A_caus={c2['spin_beta0_hz0']['max_A_caus']:.2e}, "
          f"bond A_caus={c2['bond_beta0_hz0']['max_A_caus']:.2e}, "
          f"bond Sigma_12={c2['bond_beta0_hz0']['max_Sigma_12']:.2e}, "
          f"bond D_nf={c2['bond_beta0_hz0']['max_D_nf']:.4f}", flush=True)
    print(f"  beta=1.2 bond max A_caus={c2['bond_beta1p2_hz0']['max_A_caus']:.4f}, "
          f"max Sigma_12={c2['bond_beta1p2_hz0']['max_Sigma_12']:.4f}", flush=True)

    print("[3/3] Running Exp 3: U(1)-blocked finite-size scaling (L=6,8,10,12)...", flush=True)
    exp3 = run_exp3_finite_size_scaling()

    # Evaluate locked Kill Criteria (KC-22A)
    kc1 = exp1["max_analytic_err"] <= 1e-13

    global_max_rev = max(
        exp1["max_reverse_causality"],
        exp2["max_reverse_causality"],
        exp3["max_reverse_causality"],
    )
    kc2 = global_max_rev <= 1e-14

    kc3 = (
        c2["spin_beta0_hz0"]["max_A_caus"] <= 1e-14
        and c2["bond_beta0_hz0"]["max_A_caus"] <= 1e-14
        and c2["bond_beta0_hz0"]["max_Sigma_12"] <= 1e-14
        and c2["bond_beta0_hz0"]["max_D_nf"] > 0.03
    )

    kc4_checks = {}
    kc4 = True
    for bkey in ["beta_0p8", "beta_1p2"]:
        entry = exp3["pbc_chaotic"][bkey]
        alpha = entry["alpha_diag_8_10_12"]
        err_eth_10 = entry["by_L"]["10"]["rel_err_diag_vs_ETH"]
        err_eth_12 = entry["by_L"]["12"]["rel_err_diag_vs_ETH"]
        err_lin_12 = entry["by_L"]["12"]["rel_err_diag_vs_lin"]
        ok = (-1.10 <= alpha <= -0.90) and (err_eth_10 <= 0.05) and (err_eth_12 <= 0.05) and (err_lin_12 <= 0.05)
        kc4_checks[bkey] = {
            "alpha_diag_8_10_12": alpha,
            "rel_err_ETH_L10": err_eth_10,
            "rel_err_ETH_L12": err_eth_12,
            "rel_err_lin_L12": err_lin_12,
            "pass": ok,
        }
        kc4 = kc4 and ok

    ch10 = exp3["pbc_chaotic"]["beta_1p2"]["by_L"]["10"]
    xxx10 = exp3["pbc_integrable"]["XXX"]["by_L"]["10"]
    xx10 = exp3["pbc_integrable"]["XX"]["by_L"]["10"]
    kc5 = (
        ch10["rt_rel_fluct"] < 0.35
        and xxx10["rt_rel_fluct"] > 0.42
        and xx10["rt_rel_fluct"] > 0.65
        and ch10["rt_rel_err_vs_diag"] < 0.03
    )

    all_pass = bool(kc1 and kc2 and kc3 and kc4 and kc5)

    kill_criteria = {
        "kc_22a_xx_analytic_closed_form": bool(kc1),
        "kc_22a_reverse_causality_zero": bool(kc2),
        "kc_22a_beta0_fdt_redline": bool(kc3),
        "kc_22a_eth_1_over_L_scaling": bool(kc4),
        "kc_22a_chaotic_vs_integrable_fluct": bool(kc5),
        "ALL_PASS": all_pass,
        "details": {
            "max_xx_analytic_err": exp1["max_analytic_err"],
            "global_max_reverse_causality": global_max_rev,
            "beta0_bond_peak_D_nf": c2["bond_beta0_hz0"]["max_D_nf"],
            "eth_1_over_L": kc4_checks,
            "L10_beta1p2_fluct": {
                "chaotic_rel_fluct": ch10["rt_rel_fluct"],
                "XXX_rel_fluct": xxx10["rt_rel_fluct"],
                "XX_rel_fluct": xx10["rt_rel_fluct"],
                "chaotic_rt_mean_err_vs_diag": ch10["rt_rel_err_vs_diag"],
            },
        },
    }

    payload = {
        "stage": "22A",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "exp1_xx_vacuum": exp1,
        "exp2_fdt_and_wakes": exp2,
        "exp3_finite_size_scaling": exp3,
        "kill_criteria": kill_criteria,
    }

    out_dir = pathlib.Path(__file__).resolve().parent / "results_stage22"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_name = "stage22a_causal_asymmetry_eth.json" if all_pass else "stage22a_causal_asymmetry_eth_v1_failed.json"
    out_path = out_dir / out_name
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("\n=== Stage 22A Kill Criteria Summary ===")
    for k in [
        "kc_22a_xx_analytic_closed_form",
        "kc_22a_reverse_causality_zero",
        "kc_22a_beta0_fdt_redline",
        "kc_22a_eth_1_over_L_scaling",
        "kc_22a_chaotic_vs_integrable_fluct",
        "ALL_PASS",
    ]:
        print(f"  {k:40s}: {kill_criteria[k]}")
    print(f"Saved: {out_path} ({payload['elapsed_seconds']}s)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
