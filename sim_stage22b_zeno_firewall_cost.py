#!/usr/bin/env python3
"""
Stage 22B (Antithesis): Zeno Firewall Cost — Bond-Severing Bill,
Anti-Zeno Self-Pollution Catastrophe, and Pre-Existing Correlation Rebound.

Model: L=8 OBC chaotic XXZ (Delta_z=0.8, Delta_2=0.4, h_z=0, beta=1.2),
       O1 on bond (1,2), O2 on bond (5,6) (bond coupling theta=pi/4),
       O_m continuous dephasing gamma_m * (D[sigma_3^z] + D[sigma_4^z])
       on midpoint sites C = {3, 4}, solved block-by-block across all 9 U(1) sectors.

Mandatory Adaptive Strang Splitting Rule (v2):
  n_steps = max(80, ceil(dt * max(20, 12 * gamma_m)))  ==>  gamma_m * h <= 1/12.

Kill Criteria (KC-22B, 5 locked gates):
  1. kc_22b_bond_severing_identity
  2. kc_22b_causal_cutoff
  3. kc_22b_anti_zeno_catastrophe
  4. kc_22b_preexisting_rebound
  5. kc_22b_strang_convergence
"""

from __future__ import annotations

import json
import math
import pathlib
import sys
import time
from typing import Dict, List, Tuple

import numpy as np

from sim_stage22a_causal_asymmetry_eth import (
    bond_unitary_in_sector,
    build_bond_operator_in_sector,
    build_sector_hamiltonian,
    build_u1_sectors,
    choi_observables_bond_4x4,
    trace_distance,
)


# ---------------------------------------------------------------------------
# Sector utilities for 22B
# ---------------------------------------------------------------------------

def von_neumann_entropy_nats_blocks(rho_blocks: List[np.ndarray]) -> float:
    """Exact von Neumann entropy S = -Tr(rho ln rho) in nats across U(1) blocks."""
    s = 0.0
    for rho in rho_blocks:
        rh = 0.5 * (rho + rho.conj().T)
        vals = np.linalg.eigvalsh(rh)
        vals = vals[vals > 1e-15]
        s -= float(np.sum(vals * np.log(vals)))
    return s


def build_hop_cut_in_sector(L: int, sector_states: np.ndarray, cut_sites: Tuple[int, int] = (3, 4), J: float = 1.0) -> np.ndarray:
    """
    Build H_{hop,cut} = J * sum_{j touching cut_sites} (sigma_j^+ sigma_{j+1}^- + h.c.)
    for OBC chain. For cut_sites=(3,4), cut bonds are (2,3), (3,4), (4,5).
    """
    dim = len(sector_states)
    H_cut = np.zeros((dim, dim), dtype=np.float64)
    if dim == 0:
        return H_cut

    idx_map = np.full(1 << L, -1, dtype=np.int32)
    idx_map[sector_states] = np.arange(dim, dtype=np.int32)

    cut_set = set(cut_sites)
    for j in range(L - 1):
        if (j in cut_set) or ((j + 1) in cut_set):
            bj = (sector_states >> (L - 1 - j)) & 1
            bk = (sector_states >> (L - 1 - (j + 1))) & 1
            mask = (1 << (L - 1 - j)) | (1 << (L - 1 - (j + 1)))
            diff = np.nonzero(bj != bk)[0]
            if len(diff) > 0:
                dst = idx_map[sector_states[diff] ^ mask]
                H_cut[dst, diff] += J
    return H_cut


def prepare_chain_blocks_22b(
    L: int = 8,
    J: float = 1.0,
    Delta_z: float = 0.8,
    Delta_2: float = 0.4,
    cut_sites: Tuple[int, int] = (3, 4),
    x1: int = 1,
    x2: int = 5,
    theta: float = math.pi / 4.0,
) -> List[Dict]:
    """Precompute all sector Hamiltonians, Zeno Hamiltonians, cut masks, and O1/O2 operators."""
    sectors = build_u1_sectors(L)
    blocks = []
    c0, c1 = cut_sites

    for n, states in enumerate(sectors):
        H = build_sector_hamiltonian(L, states, J=J, Delta_z=Delta_z, Delta_2=Delta_2, h_z=0.0, pbc=False)
        evals, evecs = np.linalg.eigh(H)

        H_cut = build_hop_cut_in_sector(L, states, cut_sites=cut_sites, J=J)
        H_zeno = H - H_cut
        evals_z, evecs_z = np.linalg.eigh(H_zeno)

        b0 = (states >> (L - 1 - c0)) & 1
        b1 = (states >> (L - 1 - c1)) & 1
        # Number of differing midpoint spins between basis states a and b (0, 1, or 2)
        n_diff = (b0[:, None] != b0[None, :]).astype(np.float64) + (b1[:, None] != b1[None, :]).astype(np.float64)
        zeno_mask = (n_diff == 0).astype(np.float64)

        B1, Pe1 = build_bond_operator_in_sector(L, states, x1, pbc=False)
        B2, Pe2 = build_bond_operator_in_sector(L, states, x2, pbc=False)
        W1_0, W1_1, U1_eff = bond_unitary_in_sector(B1, Pe1, theta)
        _, _, U2_eff = bond_unitary_in_sector(B2, Pe2, theta)

        blocks.append({
            "n": n,
            "states": states,
            "H": H,
            "evals": evals,
            "evecs": evecs,
            "H_cut": H_cut,
            "H_zeno": H_zeno,
            "evals_z": evals_z,
            "evecs_z": evecs_z,
            "n_diff": n_diff,
            "zeno_mask": zeno_mask,
            "W1_0": W1_0,
            "W1_1": W1_1,
            "U1_eff": U1_eff,
            "U2_eff": U2_eff,
        })
    return blocks


def thermal_rho_blocks(blocks: List[Dict], beta: float) -> Tuple[List[np.ndarray], float, float]:
    """Return computational-basis thermal density matrices per sector, E_eq, S_eq."""
    all_e = np.concatenate([b["evals"] for b in blocks])
    e0 = float(np.min(all_e))
    if beta == 0.0:
        d = len(all_e)
        ws = [np.full(len(b["evals"]), 1.0 / d, dtype=np.float64) for b in blocks]
    else:
        raw = [np.exp(-beta * (b["evals"] - e0)) for b in blocks]
        Z = float(sum(np.sum(r) for r in raw))
        ws = [r / Z for r in raw]

    rhos = []
    E_eq = 0.0
    S_eq = 0.0
    for b, w in zip(blocks, ws):
        V = b["evecs"]
        rho = (V * w[None, :]) @ V.T
        rhos.append(rho.astype(np.complex128))
        E_eq += float(np.sum(w * b["evals"]))
        wp = w[w > 1e-15]
        S_eq -= float(np.sum(wp * np.log(wp)))
    return rhos, E_eq, S_eq


def compute_deO1_reference(blocks: List[Dict], rho_eq: List[np.ndarray]) -> Tuple[float, complex]:
    """Compute Delta_E_O1 and initial c1 = <U1_eff>_beta."""
    dE = 0.0
    c1 = 0.0j
    for b, rho in zip(blocks, rho_eq):
        rho_post = 0.5 * (
            b["W1_0"] @ rho @ b["W1_0"].conj().T
            + b["W1_1"] @ rho @ b["W1_1"].conj().T
        )
        dE += float(np.real(np.trace(b["H"] @ (rho_post - rho))))
        c1 += complex(np.trace(b["U1_eff"] @ rho))
    return dE, c1


# ---------------------------------------------------------------------------
# Exact Strang evolution & Exact Zeno Limit
# ---------------------------------------------------------------------------

def evolve_firewall_strang(
    blocks: List[Dict],
    rho_eq: List[np.ndarray],
    E_eq: float,
    S_eq: float,
    c1_eq: complex,
    gamma_m: float,
    dt: float,
    n_steps_override: int | None = None,
) -> Dict[str, float]:
    """
    Propagate 4 sector-block operators (M00, M11, M01, rho_noO1) under
    d(rho)/dt = -i[H_M, rho] + gamma_m*(D[Z_3] + D[Z_4])(rho)
    using symmetric 2nd-order Strang splitting D(h/2) o U(h) o D(h/2).
    """
    if n_steps_override is not None:
        n_steps = int(n_steps_override)
    else:
        n_steps = max(80, int(math.ceil(dt * max(20.0, 12.0 * gamma_m)))) if dt > 0 else 1

    h = dt / n_steps if dt > 0 else 0.0

    J4 = np.zeros((4, 4), dtype=np.complex128)
    c2_noO1 = 0.0j
    E_noO1 = 0.0
    rho_noO1_final_blocks: List[np.ndarray] = []

    for b, rho in zip(blocks, rho_eq):
        W0, W1 = b["W1_0"], b["W1_1"]
        M00 = W0 @ rho @ W0.conj().T
        M11 = W1 @ rho @ W1.conj().T
        M01 = W0 @ rho @ W1.conj().T
        stack = np.stack([M00, M11, M01, rho.copy()], axis=0)  # (4, d, d)

        if dt > 0:
            V = b["evecs"]
            phase_h = np.exp(-1j * b["evals"] * h)
            U_h = (V * phase_h[None, :]) @ V.T
            U_hd = U_h.conj().T

            if gamma_m == 0.0:
                # Exact single-shot unitary propagation when gamma_m == 0
                phase_dt = np.exp(-1j * b["evals"] * dt)
                U_dt = (V * phase_dt[None, :]) @ V.T
                stack = U_dt @ stack @ U_dt.conj().T
            else:
                D_half = np.exp(-gamma_m * h * b["n_diff"])[None, :, :]
                D_full = np.exp(-2.0 * gamma_m * h * b["n_diff"])[None, :, :]
                stack *= D_half
                for step in range(n_steps):
                    stack = U_h @ stack @ U_hd
                    if step < n_steps - 1:
                        stack *= D_full
                    else:
                        stack *= D_half

        M00_f, M11_f, M01_f, rho_no_f = stack[0], stack[1], stack[2], stack[3]
        M10_f = M01_f.conj().T
        rho_noO1_final_blocks.append(rho_no_f)

        U2 = b["U2_eff"]
        U2d = U2.conj().T

        tr00 = np.trace(M00_f)
        tr11 = np.trace(M11_f)
        tr01 = np.trace(M01_f)
        tr10 = np.trace(M10_f)

        J4[0, 0] += tr00
        J4[1, 1] += tr00
        J4[2, 2] += tr11
        J4[3, 3] += tr11
        J4[0, 2] += tr01
        J4[1, 3] += tr01
        J4[2, 0] += tr10
        J4[3, 1] += tr10

        J4[0, 1] += np.trace(U2 @ M00_f)
        J4[2, 3] += np.trace(U2 @ M11_f)
        J4[0, 3] += np.trace(U2 @ M01_f)
        J4[2, 1] += np.trace(U2 @ M10_f)

        J4[1, 0] += np.trace(U2d @ M00_f)
        J4[3, 2] += np.trace(U2d @ M11_f)
        J4[1, 2] += np.trace(U2d @ M01_f)
        J4[3, 0] += np.trace(U2d @ M10_f)

        c2_noO1 += complex(np.trace(U2 @ rho_no_f))
        E_noO1 += float(np.real(np.trace(b["H"] @ rho_no_f)))

    J4 *= 0.25
    obs = choi_observables_bond_4x4(J4)

    # Marginals for exact A_{1->2} and A_{m->2} split
    T = (0.5 * (J4 + J4.conj().T)).reshape(2, 2, 2, 2)
    J2_with_O1 = np.einsum("abac->bc", T)
    J2_no_O1 = 0.5 * np.array([[1.0, c2_noO1], [np.conj(c2_noO1), 1.0]], dtype=np.complex128)
    J1_0 = 0.5 * np.array([[1.0, c1_eq], [np.conj(c1_eq), 1.0]], dtype=np.complex128)

    A_1to2 = trace_distance(J2_with_O1, J2_no_O1)
    A_mto2 = trace_distance(J2_no_O1, J1_0)
    S_noO1 = von_neumann_entropy_nats_blocks(rho_noO1_final_blocks)

    return {
        "gamma_m": float(gamma_m),
        "dt": float(dt),
        "n_steps": n_steps,
        "gamma_h": float(gamma_m * h),
        "D_nf": obs["D_nf"],
        "A_caus_total": obs["A_caus"],
        "A_1to2": A_1to2,
        "A_mto2": A_mto2,
        "Sigma_12": obs["Sigma_12"],
        "Sigma_21": obs["Sigma_21"],
        "Delta_E_m": float(E_noO1 - E_eq),
        "Delta_S_m": float(S_noO1 - S_eq),
    }


def evolve_exact_zeno_limit(
    blocks: List[Dict],
    rho_eq: List[np.ndarray],
    E_eq: float,
    S_eq: float,
    c1_eq: complex,
    dt: float,
) -> Dict[str, float]:
    """
    Exact zero-Trotter-error gamma_m = infinity Zeno limit:
      1. Instantaneous dephasing projection onto (z3, z4) blocks at t = 0^+
      2. Unitary evolution under H_Zeno = H_M - H_{hop,cut} for duration dt.
    """
    J4 = np.zeros((4, 4), dtype=np.complex128)
    c2_noO1 = 0.0j
    E_noO1 = 0.0
    rho_noO1_final_blocks: List[np.ndarray] = []

    for b, rho in zip(blocks, rho_eq):
        W0, W1 = b["W1_0"], b["W1_1"]
        mask = b["zeno_mask"]
        M00 = (W0 @ rho @ W0.conj().T) * mask
        M11 = (W1 @ rho @ W1.conj().T) * mask
        M01 = (W0 @ rho @ W1.conj().T) * mask
        rho_no = rho * mask

        Vz = b["evecs_z"]
        phase = np.exp(-1j * b["evals_z"] * dt)
        Uz = (Vz * phase[None, :]) @ Vz.T
        Uzd = Uz.conj().T

        M00_f = Uz @ M00 @ Uzd
        M11_f = Uz @ M11 @ Uzd
        M01_f = Uz @ M01 @ Uzd
        M10_f = M01_f.conj().T
        rho_no_f = Uz @ rho_no @ Uzd
        rho_noO1_final_blocks.append(rho_no_f)

        U2 = b["U2_eff"]
        U2d = U2.conj().T

        tr00 = np.trace(M00_f)
        tr11 = np.trace(M11_f)
        tr01 = np.trace(M01_f)
        tr10 = np.trace(M10_f)

        J4[0, 0] += tr00
        J4[1, 1] += tr00
        J4[2, 2] += tr11
        J4[3, 3] += tr11
        J4[0, 2] += tr01
        J4[1, 3] += tr01
        J4[2, 0] += tr10
        J4[3, 1] += tr10

        J4[0, 1] += np.trace(U2 @ M00_f)
        J4[2, 3] += np.trace(U2 @ M11_f)
        J4[0, 3] += np.trace(U2 @ M01_f)
        J4[2, 1] += np.trace(U2 @ M10_f)

        J4[1, 0] += np.trace(U2d @ M00_f)
        J4[3, 2] += np.trace(U2d @ M11_f)
        J4[1, 2] += np.trace(U2d @ M01_f)
        J4[3, 0] += np.trace(U2d @ M10_f)

        c2_noO1 += complex(np.trace(U2 @ rho_no_f))
        E_noO1 += float(np.real(np.trace(b["H"] @ rho_no_f)))

    J4 *= 0.25
    obs = choi_observables_bond_4x4(J4)

    T = (0.5 * (J4 + J4.conj().T)).reshape(2, 2, 2, 2)
    J2_with_O1 = np.einsum("abac->bc", T)
    J2_no_O1 = 0.5 * np.array([[1.0, c2_noO1], [np.conj(c2_noO1), 1.0]], dtype=np.complex128)
    J1_0 = 0.5 * np.array([[1.0, c1_eq], [np.conj(c1_eq), 1.0]], dtype=np.complex128)

    A_1to2 = trace_distance(J2_with_O1, J2_no_O1)
    A_mto2 = trace_distance(J2_no_O1, J1_0)
    S_noO1 = von_neumann_entropy_nats_blocks(rho_noO1_final_blocks)

    return {
        "gamma_m": "inf",
        "dt": float(dt),
        "D_nf": obs["D_nf"],
        "A_caus_total": obs["A_caus"],
        "A_1to2": A_1to2,
        "A_mto2": A_mto2,
        "Sigma_12": obs["Sigma_12"],
        "Sigma_21": obs["Sigma_21"],
        "Delta_E_m": float(E_noO1 - E_eq),
        "Delta_S_m": float(S_noO1 - S_eq),
    }


# ---------------------------------------------------------------------------
# Main 22B Experiments
# ---------------------------------------------------------------------------

def main() -> int:
    t_start = time.perf_counter()
    print("=== Stage 22B: Zeno Firewall Cost, Anti-Zeno Catastrophe & Rebound ===", flush=True)

    blocks = prepare_chain_blocks_22b(L=8, J=1.0, Delta_z=0.8, Delta_2=0.4, cut_sites=(3, 4), x1=1, x2=5, theta=math.pi / 4.0)

    # Exp 1: Exact bond-severing energy identity across beta in {0.0, 0.5, 1.2, 2.0}
    print("[1/4] Exp 1: Bond-severing energy identity...", flush=True)
    exp1_by_beta = {}
    max_id_err = 0.0
    for beta in [0.0, 0.5, 1.2, 2.0]:
        rho_eq, E_eq, S_eq = thermal_rho_blocks(blocks, beta)
        dE_O1, _ = compute_deO1_reference(blocks, rho_eq)

        rho_cut = [rho * b["zeno_mask"] for b, rho in zip(blocks, rho_eq)]
        E_cut = sum(float(np.real(np.trace(b["H"] @ r))) for b, r in zip(blocks, rho_cut))
        S_cut = von_neumann_entropy_nats_blocks(rho_cut)
        exp_H_hop_cut = sum(float(np.real(np.trace(b["H_cut"] @ r))) for b, r in zip(blocks, rho_eq))

        dE_cut = E_cut - E_eq
        dS_cut = S_cut - S_eq
        id_err = abs(dE_cut + exp_H_hop_cut)
        max_id_err = max(max_id_err, id_err)

        bkey = f"beta_{beta:.1f}".replace(".", "p")
        exp1_by_beta[bkey] = {
            "beta": beta,
            "E_eq": E_eq,
            "S_eq": S_eq,
            "Delta_E_O1": dE_O1,
            "Delta_E_cut": dE_cut,
            "minus_H_hop_cut": -exp_H_hop_cut,
            "identity_err": id_err,
            "Delta_S_cut": dS_cut,
            "ratio_dE_cut_over_dE_O1": float(dE_cut / dE_O1) if dE_O1 > 0 else None,
        }
        print(f"  beta={beta:.1f}: dE_cut={dE_cut:.6f}, -<H_hop_cut>={-exp_H_hop_cut:.6f}, "
              f"err={id_err:.2e}, dS_cut={dS_cut:.4f} nat, dE_O1={dE_O1:.6f}", flush=True)

    # Prepare main beta=1.2 thermal state
    rho_12, E_12, S_12 = thermal_rho_blocks(blocks, 1.2)
    dE_O1_12, c1_12 = compute_deO1_reference(blocks, rho_12)

    # Exp 2: Continuous-time Zeno firewall scan at dt=4.0 (plus comparison at dt=8.0)
    print("[2/4] Exp 2: Continuous-time Zeno firewall gamma_m scan (dt=4.0 & dt=8.0)...", flush=True)
    gammas = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
    scan_dt4 = []
    for g in gammas:
        rec = evolve_firewall_strang(blocks, rho_12, E_12, S_12, c1_12, g, dt=4.0)
        scan_dt4.append(rec)
        print(f"  dt=4.0 gamma={g:5.2f} (N={rec['n_steps']:3d}): Sigma_12={rec['Sigma_12']:.5f}, "
              f"A_1to2={rec['A_1to2']:.5f}, A_mto2={rec['A_mto2']:.5f}, D_nf={rec['D_nf']:.5f}, "
              f"dE_m={rec['Delta_E_m']:.4f}, dS_m={rec['Delta_S_m']:.4f}", flush=True)
    zeno_inf_dt4 = evolve_exact_zeno_limit(blocks, rho_12, E_12, S_12, c1_12, dt=4.0)
    print(f"  dt=4.0 gamma=  inf (exact): Sigma_12={zeno_inf_dt4['Sigma_12']:.2e}, "
          f"A_1to2={zeno_inf_dt4['A_1to2']:.2e}, A_mto2={zeno_inf_dt4['A_mto2']:.5f}, "
          f"D_nf={zeno_inf_dt4['D_nf']:.5f}, dE_m={zeno_inf_dt4['Delta_E_m']:.4f}, dS_m={zeno_inf_dt4['Delta_S_m']:.4f}", flush=True)

    scan_dt8 = []
    for g in gammas:
        rec = evolve_firewall_strang(blocks, rho_12, E_12, S_12, c1_12, g, dt=8.0)
        scan_dt8.append(rec)
    zeno_inf_dt8 = evolve_exact_zeno_limit(blocks, rho_12, E_12, S_12, c1_12, dt=8.0)

    # Exp 3: gamma_m = inf bond-severing shockwave trajectory over dt in [0, 8]
    print("[3/4] Exp 3: gamma_m=inf bond-severing shockwave trajectory (dt in [0, 8])...", flush=True)
    dts_shock = np.linspace(0.0, 8.0, 41)
    shock_traj = [evolve_exact_zeno_limit(blocks, rho_12, E_12, S_12, c1_12, float(t)) for t in dts_shock]

    # Exp 4: Step-size convergence & stroboscopic artifact audit
    print("[4/4] Exp 4: Strang convergence (gamma=16) & stroboscopic artifact audit (gamma=32)...", flush=True)
    rec_g16_base = [r for r in scan_dt4 if r["gamma_m"] == 16.0][0]
    rec_g16_fine = evolve_firewall_strang(
        blocks, rho_12, E_12, S_12, c1_12, 16.0, dt=4.0, n_steps_override=2 * rec_g16_base["n_steps"]
    )
    conv_diff = {
        "n_steps_base": rec_g16_base["n_steps"],
        "n_steps_fine": rec_g16_fine["n_steps"],
        "diff_D_nf": abs(rec_g16_fine["D_nf"] - rec_g16_base["D_nf"]),
        "diff_A_mto2": abs(rec_g16_fine["A_mto2"] - rec_g16_base["A_mto2"]),
        "diff_Delta_S_m": abs(rec_g16_fine["Delta_S_m"] - rec_g16_base["Delta_S_m"]),
        "diff_Sigma_12": abs(rec_g16_fine["Sigma_12"] - rec_g16_base["Sigma_12"]),
    }

    rec_g32_adapt = [r for r in scan_dt4 if r["gamma_m"] == 32.0][0]
    rec_g32_coarse = evolve_firewall_strang(blocks, rho_12, E_12, S_12, c1_12, 32.0, dt=4.0, n_steps_override=80)
    stroboscopic_audit = {
        "gamma_m": 32.0,
        "dt": 4.0,
        "adaptive": rec_g32_adapt,
        "coarse_n80": rec_g32_coarse,
        "error_Delta_S_m": abs(rec_g32_coarse["Delta_S_m"] - rec_g32_adapt["Delta_S_m"]),
        "error_Delta_E_m": abs(rec_g32_coarse["Delta_E_m"] - rec_g32_adapt["Delta_E_m"]),
        "error_D_nf": abs(rec_g32_coarse["D_nf"] - rec_g32_adapt["D_nf"]),
        "error_A_mto2": abs(rec_g32_coarse["A_mto2"] - rec_g32_adapt["A_mto2"]),
    }
    print(f"  gamma=16 halving diff: d(D_nf)={conv_diff['diff_D_nf']:.2e}, "
          f"d(A_mto2)={conv_diff['diff_A_mto2']:.2e}, d(dS_m)={conv_diff['diff_Delta_S_m']:.2e}", flush=True)
    print(f"  gamma=32 adaptive dS_m={rec_g32_adapt['Delta_S_m']:.4f} vs coarse(n=80) dS_m={rec_g32_coarse['Delta_S_m']:.4f}", flush=True)

    # Evaluate locked Kill Criteria (KC-22B)
    e12 = exp1_by_beta["beta_1p2"]
    kc1 = (
        max_id_err <= 1e-13
        and e12["Delta_E_cut"] > 2.0 * e12["Delta_E_O1"]
        and e12["Delta_S_cut"] > 0.5
    )

    rec_g0 = scan_dt4[0]
    all_records = scan_dt4 + [zeno_inf_dt4] + scan_dt8 + [zeno_inf_dt8] + shock_traj
    max_rev = max(r["Sigma_21"] for r in all_records)
    sig_ratio_32 = rec_g32_adapt["Sigma_12"] / rec_g0["Sigma_12"]
    kc2 = (
        sig_ratio_32 < 1e-3
        and zeno_inf_dt4["Sigma_12"] <= 1e-14
        and zeno_inf_dt4["A_1to2"] <= 1e-14
        and max_rev <= 1e-14
    )

    max_A_mto2 = max(r["A_mto2"] for r in scan_dt4)
    max_dE_m = max(r["Delta_E_m"] for r in scan_dt4)
    max_dS_m = max(r["Delta_S_m"] for r in scan_dt4)
    kc3 = (
        max_A_mto2 > 10.0 * rec_g0["A_1to2"]
        and max_dE_m > 3.5 * dE_O1_12
        and max_dS_m > 1.5
    )

    mid_D_nf = [r["D_nf"] for r in scan_dt4 if 1.0 <= r["gamma_m"] <= 8.0]
    min_mid_D_nf = min(mid_D_nf)
    kc4 = (min_mid_D_nf < 0.5 * zeno_inf_dt4["D_nf"]) and (zeno_inf_dt4["D_nf"] > 0.005)

    kc5 = (
        conv_diff["diff_D_nf"] < 1e-3
        and conv_diff["diff_A_mto2"] < 1e-3
        and conv_diff["diff_Delta_S_m"] < 1e-3
        and rec_g32_adapt["Delta_S_m"] < 1.0
    )

    all_pass = bool(kc1 and kc2 and kc3 and kc4 and kc5)

    kill_criteria = {
        "kc_22b_bond_severing_identity": bool(kc1),
        "kc_22b_causal_cutoff": bool(kc2),
        "kc_22b_anti_zeno_catastrophe": bool(kc3),
        "kc_22b_preexisting_rebound": bool(kc4),
        "kc_22b_strang_convergence": bool(kc5),
        "ALL_PASS": all_pass,
        "details": {
            "max_bond_severing_identity_err": max_id_err,
            "beta1p2_dE_cut_over_dE_O1": e12["ratio_dE_cut_over_dE_O1"],
            "beta1p2_dS_cut": e12["Delta_S_cut"],
            "Sigma_12_ratio_g32_over_g0": sig_ratio_32,
            "zeno_inf_Sigma_12": zeno_inf_dt4["Sigma_12"],
            "zeno_inf_A_1to2": zeno_inf_dt4["A_1to2"],
            "global_max_reverse_causality": max_rev,
            "max_A_mto2_over_A_1to2_g0": max_A_mto2 / rec_g0["A_1to2"],
            "max_dE_m_over_dE_O1": max_dE_m / dE_O1_12,
            "max_dS_m": max_dS_m,
            "min_mid_D_nf": min_mid_D_nf,
            "zeno_inf_D_nf": zeno_inf_dt4["D_nf"],
            "rebound_ratio_min_over_inf": min_mid_D_nf / zeno_inf_dt4["D_nf"],
            "g32_adaptive_dS_m": rec_g32_adapt["Delta_S_m"],
            "g16_halving_max_diff": max(conv_diff["diff_D_nf"], conv_diff["diff_A_mto2"], conv_diff["diff_Delta_S_m"]),
        },
    }

    payload = {
        "stage": "22B",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "parameters": {
            "L": 8,
            "Delta_z": 0.8,
            "Delta_2": 0.4,
            "beta_main": 1.2,
            "x1": 1,
            "x2": 5,
            "cut_sites": [3, 4],
            "theta": math.pi / 4.0,
            "Delta_E_O1_beta1p2": dE_O1_12,
        },
        "exp1_bond_severing_identity": exp1_by_beta,
        "exp2_firewall_scan_dt4": {"finite_gamma": scan_dt4, "zeno_inf": zeno_inf_dt4},
        "exp2_firewall_scan_dt8": {"finite_gamma": scan_dt8, "zeno_inf": zeno_inf_dt8},
        "exp3_zeno_shockwave_traj": shock_traj,
        "exp4_convergence_and_stroboscopic": {
            "strang_halving_g16": conv_diff,
            "stroboscopic_audit_g32": stroboscopic_audit,
        },
        "kill_criteria": kill_criteria,
    }

    out_dir = pathlib.Path(__file__).resolve().parent / "results_stage22"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_name = "stage22b_zeno_firewall_cost.json" if all_pass else "stage22b_zeno_firewall_cost_v1_failed.json"
    out_path = out_dir / out_name
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("\n=== Stage 22B Kill Criteria Summary ===")
    for k in [
        "kc_22b_bond_severing_identity",
        "kc_22b_causal_cutoff",
        "kc_22b_anti_zeno_catastrophe",
        "kc_22b_preexisting_rebound",
        "kc_22b_strang_convergence",
        "ALL_PASS",
    ]:
        print(f"  {k:40s}: {kill_criteria[k]}")
    print(f"Saved: {out_path} ({payload['elapsed_seconds']}s)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
