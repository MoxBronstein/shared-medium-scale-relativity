#!/usr/bin/env python3
"""
Stage 22C (Synthesis): Measurement-Induced Remainder Translation —
U(1) Coaxial Equatorial Disentanglement Lemma, Light-Cone/Spatial Thresholds,
Opposite Z <-> X Basis Inversion, Thermal ESD, and Extensive Communication Bill.

Initial probe state: separable |+_x, +_x>_{S1, S2} (C = 0).
Sequence: U_1(S1, M) -> V(dt) -> U_2(S2, M) -> local projective measurement on subset A_m
          of size N_m with classical broadcast of outcome k (entropy H(K) in bits).

Kill Criteria (KC-22C, 5 locked gates):
  1. kc_22c_no_signaling_and_uncond_sep
  2. kc_22c_u1_disentanglement_lemma
  3. kc_22c_lightcone_spatial_threshold
  4. kc_22c_opposite_basis_inversion_and_esd
  5. kc_22c_extensive_comm_bill
"""

from __future__ import annotations

import json
import math
import pathlib
import sys
import time
from typing import Dict, List, Sequence, Tuple

import numpy as np

from sim_stage22a_causal_asymmetry_eth import (
    bond_unitary_in_sector,
    build_bond_operator_in_sector,
    build_full_hamiltonian_from_blocks,
    build_spin_kraus_ops,
    diagonalize_u1_chain,
)


# ---------------------------------------------------------------------------
# Vectorized 2-qubit entanglement & Horodecki CHSH utilities
# ---------------------------------------------------------------------------

_SX = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
_SY = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=np.complex128)
_SZ = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)
_YY = np.kron(_SY, _SY)
_PAULI_3 = [_SX, _SY, _SZ]
_SIGMA_TENSOR = np.array(
    [[np.kron(_PAULI_3[i], _PAULI_3[j]) for j in range(3)] for i in range(3)],
    dtype=np.complex128,
)  # shape (3, 3, 4, 4)

_ROT_X_DAG = np.array([[1.0, 1.0], [1.0, -1.0]], dtype=np.complex128) / math.sqrt(2.0)
_ROT_Y_DAG = np.array([[1.0, -1.0j], [1.0, 1.0j]], dtype=np.complex128) / math.sqrt(2.0)


def concurrence_batch(rhos: np.ndarray) -> np.ndarray:
    """
    Exact Wootters concurrence for a batch of (K, 4, 4) normalized 2-qubit density matrices.
    Uses exact linear Hermitian Peres-Horodecki PPT gating (necessary & sufficient for 2 qubits)
    to eliminate sqrt(eps_mach) ~ 1e-8 roundoff amplification on separable states, then computes
    Wootters R_sq = sqrt(rho) @ rho_tilde @ sqrt(rho) strictly on entangled branches.
    """
    n = len(rhos)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    rhos_h = 0.5 * (rhos + np.swapaxes(rhos.conj(), -1, -2))

    # Linear Hermitian partial transpose on qubit 2: (batch, i1, i2, j1, j2) -> (batch, i1, j2, j1, i2)
    pt = rhos_h.reshape(-1, 2, 2, 2, 2).transpose(0, 1, 4, 3, 2).reshape(-1, 4, 4)
    pt = 0.5 * (pt + np.swapaxes(pt.conj(), -1, -2))
    min_pt_eig = np.linalg.eigvalsh(pt)[:, 0]
    ent_mask = min_pt_eig < -1e-13

    C = np.zeros(n, dtype=np.float64)
    if not np.any(ent_mask):
        return C

    rh_ent = rhos_h[ent_mask]
    evals, evecs = np.linalg.eigh(rh_ent)
    evals = np.where(evals > 1e-14, evals, 0.0)
    sqrt_e = np.sqrt(evals)
    sqrt_rho = (evecs * sqrt_e[:, None, :]) @ np.swapaxes(evecs.conj(), -1, -2)

    rho_tilde = _YY @ rh_ent.conj() @ _YY
    R_sq = sqrt_rho @ rho_tilde @ sqrt_rho
    R_sq = 0.5 * (R_sq + np.swapaxes(R_sq.conj(), -1, -2))
    lam = np.linalg.eigvalsh(R_sq)
    lam = np.sqrt(np.where(lam > 1e-26, lam, 0.0))  # ascending: lam[:, 3] is largest
    C[ent_mask] = np.maximum(0.0, lam[:, 3] - lam[:, 2] - lam[:, 1] - lam[:, 0])
    return C


def chsh_horodecki_batch(rhos: np.ndarray) -> np.ndarray:
    """
    Exact Horodecki maximum CHSH value S_CHSH = 2 * sqrt(u1 + u2) for a batch of (K, 4, 4) states,
    where u1 >= u2 >= u3 are eigenvalues of T^T T and T_{ij} = Tr(rho (sigma_i x sigma_j)).
    """
    if len(rhos) == 0:
        return np.zeros(0, dtype=np.float64)
    # T[k, i, j] = Re Tr(rho[k] @ SIGMA_TENSOR[i, j])
    T = np.real(np.einsum("kab,ijba->kij", rhos, _SIGMA_TENSOR))
    # Singular values of 3x3 real matrix T[k]
    s = np.linalg.svd(T, compute_uv=False)  # descending: s[:, 0] >= s[:, 1] >= s[:, 2]
    return 2.0 * np.sqrt(s[:, 0] ** 2 + s[:, 1] ** 2)


# ---------------------------------------------------------------------------
# Exact state preparation: Psi_w of shape (n_kept, 4, 2^L)
# ---------------------------------------------------------------------------

def thermal_eigen_weights(blocks: List[Dict], beta: float | None) -> List[np.ndarray]:
    """
    Thermal weights per U(1) sector.
    beta is None or math.isinf(beta) -> exact ground state (uniform if degenerate).
    """
    all_e = np.concatenate([b["evals"] for b in blocks])
    e0 = float(np.min(all_e))
    if beta is None or math.isinf(beta):
        deg_flags = [np.abs(b["evals"] - e0) <= 1e-11 for b in blocks]
        n_deg = int(sum(np.sum(f) for f in deg_flags))
        return [np.where(f, 1.0 / n_deg, 0.0) for f in deg_flags]
    if beta == 0.0:
        d = len(all_e)
        return [np.full(len(b["evals"]), 1.0 / d, dtype=np.float64) for b in blocks]
    raw = [np.exp(-beta * (b["evals"] - e0)) for b in blocks]
    Z = float(sum(np.sum(r) for r in raw))
    return [r / Z for r in raw]


def evolve_bond_joint_ensemble(
    blocks: List[Dict],
    L: int,
    x1: int,
    x2: int,
    theta: float,
    beta: float | None,
    dt: float,
) -> np.ndarray:
    """
    Build exact weighted pure-state ensemble Psi_w of shape (n_kept, 4, 2^L)
    for |+_x, +_x>_{S1 S2} x rho_M^{(beta)} evolved under U_2^{bond} V(dt) U_1^{bond}.
    """
    weights = thermal_eigen_weights(blocks, beta)
    dim_M = 1 << L
    psi_chunks = []

    for b, p in zip(blocks, weights):
        keep = np.nonzero(p > 1e-15)[0]
        if len(keep) == 0:
            continue
        states = b["states"]
        V = b["evecs"]
        evals = b["evals"]
        B1, Pe1 = build_bond_operator_in_sector(L, states, x1, pbc=False)
        B2, Pe2 = build_bond_operator_in_sector(L, states, x2, pbc=False)
        W1_0, W1_1, _ = bond_unitary_in_sector(B1, Pe1, theta)
        W2_0, W2_1, _ = bond_unitary_in_sector(B2, Pe2, theta)

        # Propagator U_dt in computational basis of this U(1) sector
        phase = np.exp(-1j * evals * dt)
        U_dt = (V * phase[None, :]) @ V.T

        # Kept eigenstates (columns: d_sec x n_k)
        psi_in = V[:, keep].astype(np.complex128)
        sqrt_p = np.sqrt(p[keep])

        # Apply U_1 then U_dt
        phi_0 = U_dt @ (W1_0 @ psi_in)
        phi_1 = U_dt @ (W1_1 @ psi_in)

        # Apply U_2 with 0.5 amplitude from |+_x, +_x>
        chi_00 = 0.5 * (W2_0 @ phi_0) * sqrt_p[None, :]
        chi_01 = 0.5 * (W2_1 @ phi_0) * sqrt_p[None, :]
        chi_10 = 0.5 * (W2_0 @ phi_1) * sqrt_p[None, :]
        chi_11 = 0.5 * (W2_1 @ phi_1) * sqrt_p[None, :]

        chunk = np.zeros((len(keep), 4, dim_M), dtype=np.complex128)
        chunk[:, 0, states] = chi_00.T
        chunk[:, 1, states] = chi_01.T
        chunk[:, 2, states] = chi_10.T
        chunk[:, 3, states] = chi_11.T
        psi_chunks.append(chunk)

    return np.concatenate(psi_chunks, axis=0)


def evolve_spin_joint_ensemble(
    blocks: List[Dict],
    L: int,
    x1: int,
    x2: int,
    theta: float,
    beta: float | None,
    dt: float,
) -> np.ndarray:
    """
    Build exact weighted pure-state ensemble Psi_w of shape (n_kept, 4, 2^L)
    for |+_x, +_x>_{S1 S2} x rho_M^{(beta)} evolved under U_2^{spin} V(dt) U_1^{spin}.
    """
    evals, evecs = build_full_hamiltonian_from_blocks(L, blocks)
    e0 = float(np.min(evals))
    if beta is None or math.isinf(beta):
        mask = np.abs(evals - e0) <= 1e-11
        p = np.where(mask, 1.0 / np.sum(mask), 0.0)
    elif beta == 0.0:
        p = np.full(len(evals), 1.0 / len(evals), dtype=np.float64)
    else:
        w = np.exp(-beta * (evals - e0))
        p = w / np.sum(w)

    keep = np.nonzero(p > 1e-15)[0]
    psi_in = evecs[:, keep].astype(np.complex128)  # (dim, n_k)
    sqrt_p = np.sqrt(p[keep])

    K1 = build_spin_kraus_ops(L, x1, theta)
    K2 = build_spin_kraus_ops(L, x2, theta)

    # Full propagator V(dt)
    phase = np.exp(-1j * evals * dt)
    U_dt = (evecs * phase[None, :]) @ evecs.T

    # After U_1 on |+_x>_{S1} x |psi>
    s2inv = 1.0 / math.sqrt(2.0)
    phi_0 = U_dt @ (s2inv * ((K1[(0, 0)] + K1[(0, 1)]) @ psi_in))
    phi_1 = U_dt @ (s2inv * ((K1[(1, 0)] + K1[(1, 1)]) @ psi_in))

    # After U_2 on |+_x>_{S2}
    A2_0 = s2inv * (K2[(0, 0)] + K2[(0, 1)])
    A2_1 = s2inv * (K2[(1, 0)] + K2[(1, 1)])

    chi_00 = (A2_0 @ phi_0) * sqrt_p[None, :]
    chi_01 = (A2_1 @ phi_0) * sqrt_p[None, :]
    chi_10 = (A2_0 @ phi_1) * sqrt_p[None, :]
    chi_11 = (A2_1 @ phi_1) * sqrt_p[None, :]

    out = np.empty((len(keep), 4, 1 << L), dtype=np.complex128)
    out[:, 0, :] = chi_00.T
    out[:, 1, :] = chi_01.T
    out[:, 2, :] = chi_10.T
    out[:, 3, :] = chi_11.T
    return out


# ---------------------------------------------------------------------------
# Measurement & Remainder Translation Evaluator
# ---------------------------------------------------------------------------

def rotate_psi_local_bases(Psi_w: np.ndarray, L: int, bases: Sequence[str]) -> np.ndarray:
    """Apply local basis rotations ('Z', 'X', 'Y') to each medium site axis."""
    n_k = Psi_w.shape[0]
    arr = Psi_w.reshape((n_k, 4) + (2,) * L)
    for j, b in enumerate(bases):
        if b == "Z":
            continue
        R = _ROT_X_DAG if b == "X" else _ROT_Y_DAG
        axis = 2 + j
        # Contract R[new, old] with arr[..., old, ...]
        arr = np.tensordot(R, arr, axes=([1], [axis]))
        arr = np.moveaxis(arr, 0, axis)
    return arr


def evaluate_subset_measurement(
    Psi_w: np.ndarray,
    L: int,
    measured_sites: Sequence[int],
    bases_all: Sequence[str],
    compute_dead_bond: Tuple[int, int] | None = None,
) -> Dict[str, float]:
    """
    Evaluate local projective measurement on measured_sites (in local bases bases_all),
    tracing out all unmeasured sites. Checks exact no-signaling and unconditional separability.
    """
    n_k = Psi_w.shape[0]
    # Unconditional state directly from Psi_w
    A_un = Psi_w.transpose(1, 0, 2).reshape(4, -1)
    rho_uncond = A_un @ A_un.conj().T
    C_uncond = float(concurrence_batch(rho_uncond[None, :, :])[0])

    # Rotate measured sites into requested bases
    eff_bases = ["Z"] * L
    for s in measured_sites:
        eff_bases[s] = bases_all[s]
    arr = rotate_psi_local_bases(Psi_w, L, eff_bases)

    N_m = len(measured_sites)
    meas_list = list(measured_sites)
    traced_list = [j for j in range(L) if j not in meas_list]

    # Reorder axes to (measured_sites..., 4_S1S2, n_k, traced_sites...)
    perm = [2 + s for s in meas_list] + [1, 0] + [2 + s for s in traced_list]
    arr_t = np.transpose(arr, perm)
    K = 1 << N_m
    A = arr_t.reshape(K, 4, -1)

    # Batched GEMM for all K unnormalized 4x4 conditional states
    rhos_unnorm = A @ np.swapaxes(A.conj(), -1, -2)

    # Strict no-signaling average audit
    rho_avg = np.sum(rhos_unnorm, axis=0)
    no_sig_err = float(np.max(np.abs(rho_avg - rho_uncond)))

    p_k = np.real(np.trace(rhos_unnorm, axis1=1, axis2=2))
    p_pos = p_k[p_k > 1e-15]
    H_K = float(-np.sum(p_pos * np.log2(p_pos))) if len(p_pos) > 0 else 0.0

    valid = p_k > 1e-14
    rhos_norm = rhos_unnorm[valid] / p_k[valid, None, None]
    C_vals = concurrence_batch(rhos_norm)
    S_vals = chsh_horodecki_batch(rhos_norm)

    p_valid = p_k[valid]
    C_bar = float(np.sum(p_valid * C_vals))
    S_bar = float(np.sum(p_valid * S_vals))

    res = {
        "N_m": N_m,
        "C_bar": C_bar,
        "S_CHSH_bar": S_bar,
        "H_K_bits": H_K,
        "C_uncond": C_uncond,
        "no_sig_err": no_sig_err,
    }

    if compute_dead_bond is not None and N_m == L and meas_list == list(range(L)):
        b0, b1 = compute_dead_bond
        outcomes = np.arange(K, dtype=np.int32)
        bit0 = (outcomes >> (L - 1 - b0)) & 1
        bit1 = (outcomes >> (L - 1 - b1)) & 1
        dead_mask = (bit0 == bit1) & valid
        if np.any(dead_mask):
            C_all = np.zeros(K, dtype=np.float64)
            C_all[valid] = C_vals
            res["C_dead_max"] = float(np.max(C_all[dead_mask]))
            res["C_dead_mean"] = float(np.sum(p_k[dead_mask] * C_all[dead_mask]) / np.sum(p_k[dead_mask]))
        else:
            res["C_dead_max"] = 0.0
            res["C_dead_mean"] = 0.0

    return res


def evaluate_coarse_grained_measurements(Psi_w: np.ndarray, L: int) -> Dict[str, Dict[str, float]]:
    """
    Evaluate 1-bit global Z-parity, 1-bit global X-parity, and total U(1) charge Q coarse-grainings.
    """
    A_un = Psi_w.transpose(1, 0, 2).reshape(4, -1)
    rho_uncond = A_un @ A_un.conj().T
    C_uncond = float(concurrence_batch(rho_uncond[None, :, :])[0])

    K_full = 1 << L
    outcomes = np.arange(K_full, dtype=np.int32)
    pop = np.zeros(K_full, dtype=np.int32)
    for j in range(L):
        pop += (outcomes >> j) & 1

    def group_from_psi(psi_basis: np.ndarray, group_ids: np.ndarray, n_groups: int) -> Dict[str, float]:
        # psi_basis: (n_k, 4, 2^L)
        A = psi_basis.transpose(2, 1, 0)  # (2^L, 4, n_k)
        rhos_k = A @ np.swapaxes(A.conj(), -1, -2)  # (2^L, 4, 4)
        rhos_g = np.zeros((n_groups, 4, 4), dtype=np.complex128)
        for g in range(n_groups):
            idx = np.nonzero(group_ids == g)[0]
            if len(idx) > 0:
                rhos_g[g] = np.sum(rhos_k[idx], axis=0)
        no_sig = float(np.max(np.abs(np.sum(rhos_g, axis=0) - rho_uncond)))
        p_g = np.real(np.trace(rhos_g, axis1=1, axis2=2))
        p_pos = p_g[p_g > 1e-15]
        H_g = float(-np.sum(p_pos * np.log2(p_pos))) if len(p_pos) > 0 else 0.0
        valid = p_g > 1e-14
        C_vals = concurrence_batch(rhos_g[valid] / p_g[valid, None, None])
        return {
            "C_bar": float(np.sum(p_g[valid] * C_vals)),
            "H_K_bits": H_g,
            "C_uncond": C_uncond,
            "no_sig_err": no_sig,
        }

    # Z-basis coarse-grainings
    res_parity_Z = group_from_psi(Psi_w, pop % 2, 2)
    res_charge_Q = group_from_psi(Psi_w, pop, L + 1)

    # X-basis 1-bit parity
    Psi_X = rotate_psi_local_bases(Psi_w, L, ["X"] * L).reshape(Psi_w.shape[0], 4, K_full)
    res_parity_X = group_from_psi(Psi_X, pop % 2, 2)

    return {
        "parity_Z_1bit": res_parity_Z,
        "parity_X_1bit": res_parity_X,
        "total_charge_Q": res_charge_Q,
    }


# ---------------------------------------------------------------------------
# Main 22C Experiments
# ---------------------------------------------------------------------------

def main() -> int:
    t_start = time.perf_counter()
    print("=== Stage 22C: Measurement-Induced Remainder Translation ===", flush=True)

    # Diagonalize L=6, 8, 10 chaotic XXZ OBC and L=8 integrable XX OBC
    print("[0/4] Diagonalizing OBC chains (L=6,8,10 chaotic XXZ + L=8 XX)...", flush=True)
    blocks_ch6 = diagonalize_u1_chain(6, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=False)
    blocks_ch8 = diagonalize_u1_chain(8, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=False)
    blocks_ch10 = diagonalize_u1_chain(10, J=1.0, Delta_z=0.8, Delta_2=0.4, h_z=0.0, pbc=False)
    blocks_xx8 = diagonalize_u1_chain(8, J=1.0, Delta_z=0.0, Delta_2=0.0, h_z=0.0, pbc=False)

    max_no_sig = 0.0
    max_C_uncond = 0.0

    def track_audit(r: Dict[str, float]) -> None:
        nonlocal max_no_sig, max_C_uncond
        max_no_sig = max(max_no_sig, r["no_sig_err"])
        max_C_uncond = max(max_C_uncond, r["C_uncond"])

    # -----------------------------------------------------------------------
    # Exp 1: U(1) Coaxial Equatorial Disentanglement No-Go Lemma
    # -----------------------------------------------------------------------
    print("[1/4] Exp 1: U(1) coaxial equatorial disentanglement lemma (L=8, dt=4.0, bond)...", flush=True)
    betas_exp1 = [math.inf, 2.0, 1.2, 0.7, 0.5]
    all_8 = list(range(8))
    b_Z = ["Z"] * 8
    b_Z_XX56 = ["Z", "Z", "Z", "Z", "Z", "X", "X", "Z"]
    b_Z_YY56 = ["Z", "Z", "Z", "Z", "Z", "Y", "Y", "Z"]
    b_Z_XY56 = ["Z", "Z", "Z", "Z", "Z", "X", "Y", "Z"]

    exp1 = {}
    for beta in betas_exp1:
        bkey = "inf" if math.isinf(beta) else f"{beta:.1f}"
        Psi = evolve_bond_joint_ensemble(blocks_ch8, 8, 1, 5, math.pi / 4.0, beta, dt=4.0)
        r_Z = evaluate_subset_measurement(Psi, 8, all_8, b_Z, compute_dead_bond=(5, 6))
        r_XX = evaluate_subset_measurement(Psi, 8, all_8, b_Z_XX56)
        r_YY = evaluate_subset_measurement(Psi, 8, all_8, b_Z_YY56)
        r_XY = evaluate_subset_measurement(Psi, 8, all_8, b_Z_XY56)
        for r in (r_Z, r_XX, r_YY, r_XY):
            track_audit(r)
        exp1[bkey] = {
            "Z_all": r_Z,
            "Z_rest_XX_56": r_XX,
            "Z_rest_YY_56": r_YY,
            "Z_rest_XY_56": r_XY,
        }
        print(f"  beta={bkey:>4s}: Z={r_Z['C_bar']:.5f} (dead={r_Z['C_dead_max']:.1e}), "
              f"XX_56={r_XX['C_bar']:.2e}, YY_56={r_YY['C_bar']:.2e}, XY_56={r_XY['C_bar']:.5f}", flush=True)

    # -----------------------------------------------------------------------
    # Exp 2: Light-Cone & Spatial Coverage Dual Threshold (L=8, bond, beta=2.0)
    # -----------------------------------------------------------------------
    print("[2/4] Exp 2: Light-cone & spatial coverage dual threshold (L=8, beta=2.0, XXZ vs XX)...", flush=True)
    dts_exp2 = [0.0, 1.0, 2.0, 3.0, 4.0, 6.0, 10.0]
    subsets_L8 = {
        0: [],
        2: [3, 4],
        4: [2, 3, 4, 5],
        6: [1, 2, 3, 4, 5, 6],
        8: [0, 1, 2, 3, 4, 5, 6, 7],
    }
    exp2 = {"dts": dts_exp2, "N_ms": [0, 2, 4, 6, 8], "chaotic_XXZ": {}, "integrable_XX": {}}
    for label, blks in [("chaotic_XXZ", blocks_ch8), ("integrable_XX", blocks_xx8)]:
        for dt in dts_exp2:
            Psi = evolve_bond_joint_ensemble(blks, 8, 1, 5, math.pi / 4.0, 2.0, dt=dt)
            dt_key = f"{dt:.1f}"
            exp2[label][dt_key] = {}
            for nm, sites in subsets_L8.items():
                r = evaluate_subset_measurement(Psi, 8, sites, b_Z)
                track_audit(r)
                exp2[label][dt_key][str(nm)] = r
    # Also record dt=0, N_m=8 spacelike harvesting controls at beta=inf and beta=1.2
    spacelike_controls = {}
    for b_ctrl, b_lbl in [(math.inf, "beta_inf"), (2.0, "beta_2p0"), (1.2, "beta_1p2")]:
        Psi_c = evolve_bond_joint_ensemble(blocks_ch8, 8, 1, 5, math.pi / 4.0, b_ctrl, dt=0.0)
        rc = evaluate_subset_measurement(Psi_c, 8, all_8, b_Z)
        track_audit(rc)
        # Also record PPT negative-branch count and max negativity
        A_c = Psi_c.transpose(2, 1, 0)
        rhos_c = A_c @ np.swapaxes(A_c.conj(), -1, -2)
        pc = np.real(np.trace(rhos_c, axis1=1, axis2=2))
        val_c = pc > 1e-14
        rhos_cn = rhos_c[val_c] / pc[val_c, None, None]
        pt_c = rhos_cn.reshape(-1, 2, 2, 2, 2).transpose(0, 1, 4, 3, 2).reshape(-1, 4, 4)
        pt_c = 0.5 * (pt_c + np.swapaxes(pt_c.conj(), -1, -2))
        min_eigs = np.linalg.eigvalsh(pt_c)[:, 0]
        n_neg = int(np.sum(min_eigs < -1e-13))
        max_neg = float(max(0.0, -np.min(min_eigs))) if len(min_eigs) > 0 else 0.0
        rc["n_npt_branches"] = n_neg
        rc["max_ppt_negativity"] = max_neg
        spacelike_controls[b_lbl] = rc
    exp2["spacelike_dt0_controls_XXZ"] = spacelike_controls

    print(f"  XXZ(dt=0,Nm=8)={exp2['chaotic_XXZ']['0.0']['8']['C_bar']:.3e} "
          f"(partial max={max(exp2['chaotic_XXZ']['0.0'][str(n)]['C_bar'] for n in (0,2,4,6)):.1e}, "
          f"XX(dt=0,Nm=8)={exp2['integrable_XX']['0.0']['8']['C_bar']:.1e}), "
          f"(dt=4,Nm=2)={exp2['chaotic_XXZ']['4.0']['2']['C_bar']:.1e}, "
          f"(dt=4,Nm=4)={exp2['chaotic_XXZ']['4.0']['4']['C_bar']:.4f}, "
          f"(dt=6,Nm=8)={exp2['chaotic_XXZ']['6.0']['8']['C_bar']:.4f}", flush=True)
    print(f"  Spacelike dt=0, Nm=8 controls: beta=inf C={spacelike_controls['beta_inf']['C_bar']:.5f}, "
          f"beta=2.0 C={spacelike_controls['beta_2p0']['C_bar']:.5f} ({spacelike_controls['beta_2p0']['n_npt_branches']} NPT branches), "
          f"beta=1.2 C={spacelike_controls['beta_1p2']['C_bar']:.2e}", flush=True)
    print(f"  Late-time dt=10, Nm=8: XXZ={exp2['chaotic_XXZ']['10.0']['8']['C_bar']:.4f} "
          f"vs XX={exp2['integrable_XX']['10.0']['8']['C_bar']:.4f}", flush=True)

    # -----------------------------------------------------------------------
    # Exp 3: Finite-Temperature Sweep & Opposite Z <-> X Basis Inversion (L=8, dt=4.0)
    # -----------------------------------------------------------------------
    print("[3/4] Exp 3: Temperature sweep & opposite Z<->X basis inversion (spin vs bond)...", flush=True)
    betas_exp3 = [math.inf, 4.0, 3.0, 2.5, 2.0, 1.6, 1.2, 0.9, 0.7, 0.5, 0.3, 0.0]
    b_X = ["X"] * 8
    exp3 = {"betas": ["inf" if math.isinf(b) else b for b in betas_exp3], "spin": {}, "bond": {}}

    for beta in betas_exp3:
        bkey = "inf" if math.isinf(beta) else f"{beta:.1f}"
        # spin (theta = pi/2, x1=1, x2=6)
        Psi_sp = evolve_spin_joint_ensemble(blocks_ch8, 8, 1, 6, math.pi / 2.0, beta, dt=4.0)
        sp_Z = evaluate_subset_measurement(Psi_sp, 8, all_8, b_Z)
        sp_X = evaluate_subset_measurement(Psi_sp, 8, all_8, b_X)
        sp_cg = evaluate_coarse_grained_measurements(Psi_sp, 8)
        for r in (sp_Z, sp_X, sp_cg["parity_Z_1bit"], sp_cg["parity_X_1bit"], sp_cg["total_charge_Q"]):
            track_audit(r)
        exp3["spin"][bkey] = {"Z": sp_Z, "X": sp_X, "coarse_grained": sp_cg}

        # bond (theta = pi/4, x1=1, x2=5)
        Psi_bd = evolve_bond_joint_ensemble(blocks_ch8, 8, 1, 5, math.pi / 4.0, beta, dt=4.0)
        bd_Z = evaluate_subset_measurement(Psi_bd, 8, all_8, b_Z)
        bd_X = evaluate_subset_measurement(Psi_bd, 8, all_8, b_X)
        bd_cg = evaluate_coarse_grained_measurements(Psi_bd, 8)
        for r in (bd_Z, bd_X, bd_cg["parity_Z_1bit"], bd_cg["parity_X_1bit"], bd_cg["total_charge_Q"]):
            track_audit(r)
        exp3["bond"][bkey] = {"Z": bd_Z, "X": bd_X, "coarse_grained": bd_cg}

        print(f"  beta={bkey:>4s} | spin: CZ={sp_Z['C_bar']:.4f}, CX={sp_X['C_bar']:.4f}, Smax={max(sp_Z['S_CHSH_bar'], sp_X['S_CHSH_bar']):.3f} "
              f"| bond: CZ={bd_Z['C_bar']:.4f}, CX={bd_X['C_bar']:.4f}, Smax={max(bd_Z['S_CHSH_bar'], bd_X['S_CHSH_bar']):.3f}", flush=True)

    # -----------------------------------------------------------------------
    # Exp 4: Finite-Size Scaling (L in {6, 8, 10}) & Extensive Comm Bill
    # -----------------------------------------------------------------------
    print("[4/4] Exp 4: Finite-size scaling (L=6,8,10) & extensive communication bill...", flush=True)
    betas_exp4 = [math.inf, 2.0, 1.2, 0.7]
    configs_exp4 = [
        ("L6_d4_dt4", 6, blocks_ch6, 0, 4, 4.0),
        ("L8_d4_dt4", 8, blocks_ch8, 1, 5, 4.0),
        ("L10_d4_dt4", 10, blocks_ch10, 2, 6, 4.0),
        ("L10_d6_dt6", 10, blocks_ch10, 1, 7, 6.0),
    ]
    exp4 = {}
    for cname, Lc, blks, x1, x2, dt in configs_exp4:
        exp4[cname] = {"L": Lc, "x1": x1, "x2": x2, "d": x2 - x1, "dt": dt, "by_beta": {}}
        all_L = list(range(Lc))
        for beta in betas_exp4:
            bkey = "inf" if math.isinf(beta) else f"{beta:.1f}"
            Psi = evolve_bond_joint_ensemble(blks, Lc, x1, x2, math.pi / 4.0, beta, dt=dt)
            rZ = evaluate_subset_measurement(Psi, Lc, all_L, ["Z"] * Lc)
            rX = evaluate_subset_measurement(Psi, Lc, all_L, ["X"] * Lc)
            track_audit(rZ)
            track_audit(rX)
            rZ["H_K_per_site"] = rZ["H_K_bits"] / Lc
            rX["H_K_per_site"] = rX["H_K_bits"] / Lc
            exp4[cname]["by_beta"][bkey] = {"Z": rZ, "X": rX}
        r07 = exp4[cname]["by_beta"]["0.7"]
        print(f"  {cname:10s} (beta=0.7): CZ={r07['Z']['C_bar']:.5f}, CX={r07['X']['C_bar']:.5f}, "
              f"HZ/L={r07['Z']['H_K_per_site']:.4f} bit/site", flush=True)

    # -----------------------------------------------------------------------
    # Evaluate locked Kill Criteria (KC-22C, 5 gates)
    # -----------------------------------------------------------------------
    kc1 = (max_no_sig <= 1e-14) and (max_C_uncond <= 1e-12)

    max_XX56 = max(exp1[bk]["Z_rest_XX_56"]["C_bar"] for bk in exp1)
    max_YY56 = max(exp1[bk]["Z_rest_YY_56"]["C_bar"] for bk in exp1)
    max_dead = max(exp1[bk]["Z_all"]["C_dead_max"] for bk in exp1)
    diff_XY_Z_inf = abs(exp1["inf"]["Z_rest_XY_56"]["C_bar"] - exp1["inf"]["Z_all"]["C_bar"])
    val_XY_inf = exp1["inf"]["Z_rest_XY_56"]["C_bar"]
    kc2 = (
        max_XX56 <= 1e-7
        and max_YY56 <= 1e-7
        and max_dead <= 1e-12
        and diff_XY_Z_inf < 1e-6
        and val_XY_inf > 0.25
    )

    c_dt0_nm8 = exp2["chaotic_XXZ"]["0.0"]["8"]["C_bar"]
    c_dt0_partial_max = max(exp2["chaotic_XXZ"]["0.0"][str(nm)]["C_bar"] for nm in (0, 2, 4, 6))
    c_dt0_xx_nm8 = exp2["integrable_XX"]["0.0"]["8"]["C_bar"]
    c_dt4_nm2 = exp2["chaotic_XXZ"]["4.0"]["2"]["C_bar"]
    c_dt4_nm4 = exp2["chaotic_XXZ"]["4.0"]["4"]["C_bar"]
    c_dt6_nm8 = exp2["chaotic_XXZ"]["6.0"]["8"]["C_bar"]
    c_dt10_ch = exp2["chaotic_XXZ"]["10.0"]["8"]["C_bar"]
    c_dt10_xx = exp2["integrable_XX"]["10.0"]["8"]["C_bar"]
    lightcone_amp_ratio = c_dt6_nm8 / c_dt0_nm8 if c_dt0_nm8 > 0 else math.inf
    kc3 = (
        c_dt0_partial_max <= 1e-12
        and c_dt0_xx_nm8 <= 1e-12
        and (1e-4 < c_dt0_nm8 < 1e-3)
        and lightcone_amp_ratio > 500.0
        and c_dt4_nm2 <= 1e-12
        and c_dt4_nm4 > 0.05
        and c_dt6_nm8 > 0.25
        and c_dt10_ch > 2.0 * c_dt10_xx
    )

    sp_inf_S = max(exp3["spin"]["inf"]["Z"]["S_CHSH_bar"], exp3["spin"]["inf"]["X"]["S_CHSH_bar"])
    bd_inf_S = max(exp3["bond"]["inf"]["Z"]["S_CHSH_bar"], exp3["bond"]["inf"]["X"]["S_CHSH_bar"])
    sp_inv = (
        exp3["spin"]["inf"]["X"]["C_bar"] > exp3["spin"]["inf"]["Z"]["C_bar"]
        and exp3["spin"]["1.2"]["Z"]["C_bar"] > 3.0 * exp3["spin"]["1.2"]["X"]["C_bar"]
    )
    bd_inv = (
        exp3["bond"]["inf"]["Z"]["C_bar"] > exp3["bond"]["inf"]["X"]["C_bar"]
        and exp3["bond"]["0.7"]["X"]["C_bar"] > 2.5 * exp3["bond"]["0.7"]["Z"]["C_bar"]
    )
    esd_ok = all(
        exp3[c][bk][b]["C_bar"] <= 1e-12
        for c in ("spin", "bond")
        for bk in ("0.3", "0.0")
        for b in ("Z", "X")
    )
    max_bond_cg = max(
        exp3["bond"][bk]["coarse_grained"][cg]["C_bar"]
        for bk in exp3["bond"]
        for cg in ("parity_Z_1bit", "parity_X_1bit", "total_charge_Q")
    )
    kc4 = (sp_inf_S > 2.1) and (bd_inf_S > 2.1) and sp_inv and bd_inv and esd_ok and (max_bond_cg <= 1e-12)

    hz_dens = [
        exp4["L6_d4_dt4"]["by_beta"]["0.7"]["Z"]["H_K_per_site"],
        exp4["L8_d4_dt4"]["by_beta"]["0.7"]["Z"]["H_K_per_site"],
        exp4["L10_d4_dt4"]["by_beta"]["0.7"]["Z"]["H_K_per_site"],
    ]
    hz_spread = max(hz_dens) - min(hz_dens)
    l10_07 = exp4["L10_d4_dt4"]["by_beta"]["0.7"]
    l10_ratio = l10_07["X"]["C_bar"] / l10_07["Z"]["C_bar"] if l10_07["Z"]["C_bar"] > 0 else math.inf
    kc5 = (
        all(0.87 <= h <= 0.93 for h in hz_dens)
        and hz_spread < 0.03
        and l10_07["X"]["C_bar"] > 5.0 * l10_07["Z"]["C_bar"]
    )

    all_pass = bool(kc1 and kc2 and kc3 and kc4 and kc5)

    kill_criteria = {
        "kc_22c_no_signaling_and_uncond_sep": bool(kc1),
        "kc_22c_u1_disentanglement_lemma": bool(kc2),
        "kc_22c_lightcone_spatial_threshold": bool(kc3),
        "kc_22c_opposite_basis_inversion_and_esd": bool(kc4),
        "kc_22c_extensive_comm_bill": bool(kc5),
        "ALL_PASS": all_pass,
        "details": {
            "global_max_no_sig_err": max_no_sig,
            "global_max_C_uncond": max_C_uncond,
            "max_C_XX56": max_XX56,
            "max_C_YY56": max_YY56,
            "max_C_dead": max_dead,
            "XY56_vs_Z_diff_beta_inf": diff_XY_Z_inf,
            "XY56_C_beta_inf": val_XY_inf,
            "dt0_partial_max_XXZ": c_dt0_partial_max,
            "dt0_Nm8_XX": c_dt0_xx_nm8,
            "dt0_Nm8_XXZ_spacelike_harvest": c_dt0_nm8,
            "lightcone_amplification_dt6_over_dt0": lightcone_amp_ratio,
            "late_time_dt10_ratio_XXZ_over_XX": c_dt10_ch / c_dt10_xx if c_dt10_xx > 0 else None,
            "spin_beta_inf_S_CHSH": sp_inf_S,
            "bond_beta_inf_S_CHSH": bd_inf_S,
            "spin_beta1p2_CZ_over_CX": exp3["spin"]["1.2"]["Z"]["C_bar"] / max(exp3["spin"]["1.2"]["X"]["C_bar"], 1e-16),
            "bond_beta0p7_CX_over_CZ": exp3["bond"]["0.7"]["X"]["C_bar"] / max(exp3["bond"]["0.7"]["Z"]["C_bar"], 1e-16),
            "max_bond_coarse_grained_C": max_bond_cg,
            "H_Z_per_site_L6_8_10_beta0p7": hz_dens,
            "H_Z_per_site_spread": hz_spread,
            "L10_d4_beta0p7_CX_over_CZ": l10_ratio,
        },
    }

    payload = {
        "stage": "22C",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "exp1_u1_disentanglement": exp1,
        "exp2_lightcone_spatial": exp2,
        "exp3_temp_sweep_and_inversion": exp3,
        "exp4_finite_size_comm_bill": exp4,
        "kill_criteria": kill_criteria,
    }

    out_dir = pathlib.Path(__file__).resolve().parent / "results_stage22"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_name = "stage22c_remainder_translation.json" if all_pass else "stage22c_remainder_translation_v1_failed.json"
    out_path = out_dir / out_name
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("\n=== Stage 22C Kill Criteria Summary ===")
    for k in [
        "kc_22c_no_signaling_and_uncond_sep",
        "kc_22c_u1_disentanglement_lemma",
        "kc_22c_lightcone_spatial_threshold",
        "kc_22c_opposite_basis_inversion_and_esd",
        "kc_22c_extensive_comm_bill",
        "ALL_PASS",
    ]:
        print(f"  {k:44s}: {kill_criteria[k]}")
    print(f"Saved: {out_path} ({payload['elapsed_seconds']}s)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
