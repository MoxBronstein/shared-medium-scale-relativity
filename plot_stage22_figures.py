#!/usr/bin/env python3
"""
Generate three publication-grade 4-panel vector figures (PDF + 300-dpi PNG)
directly from the verified Stage 22A / 22B / 22C JSON datasets.

Styling strictly follows PRA / PRX Quantum conventions:
  - STIX serif math and body fonts
  - Closed 4-sided spines with inward ticks on all sides
  - No background grids, no top suptitle, no KC PASS badges
"""

from __future__ import annotations

import json
import pathlib
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


def configure_pra_style() -> None:
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "DejaVu Serif", "Times New Roman"],
        "mathtext.fontset": "stix",
        "font.size": 9.5,
        "axes.labelsize": 10.0,
        "axes.titlesize": 10.0,
        "xtick.labelsize": 8.8,
        "ytick.labelsize": 8.8,
        "legend.fontsize": 7.8,
        "axes.linewidth": 0.85,
        "axes.grid": False,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "xtick.major.size": 4.0,
        "ytick.major.size": 4.0,
        "xtick.minor.size": 2.0,
        "ytick.minor.size": 2.0,
        "lines.linewidth": 1.4,
        "lines.markersize": 4.5,
        "legend.frameon": True,
        "legend.framealpha": 0.88,
        "legend.edgecolor": "#cccccc",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.06,
    })


NAVY = "#1b4f72"
BRICK = "#a93226"
GREEN = "#1e8449"
SLATE = "#4d5656"
AMBER = "#b7950b"
PLUM = "#5b2c6f"


def add_panel_label(ax: plt.Axes, label: str, x: float = 0.03, y: float = 0.94) -> None:
    ax.text(
        x, y, label, transform=ax.transAxes,
        fontsize=10.5, fontweight="bold", va="top", ha="left",
    )


def save_dual(fig: plt.Figure, out_dir: pathlib.Path, fig_dir: pathlib.Path, stem: str) -> None:
    for d in (out_dir, fig_dir):
        d.mkdir(parents=True, exist_ok=True)
        fig.savefig(d / f"{stem}.pdf")
        fig.savefig(d / f"{stem}.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 22A: Causal Asymmetry, Light-Cone Leakage, and FDT-ETH 1/L Drift
# ---------------------------------------------------------------------------

def plot_stage22a(d22a: dict, out_dir: pathlib.Path, fig_dir: pathlib.Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.8))
    fig.subplots_adjust(wspace=0.28, hspace=0.28)

    # (a) XX polarized vacuum two-tier light-cone leakage (theta = pi/2)
    ax = axes[0, 0]
    e1 = d22a["exp1_xx_vacuum"]
    dts1 = np.array(e1["dts"])
    th = e1["thetas"]["pi_over_2"]
    ax.plot(dts1, th["D_nf_analytic"], "-", color=NAVY, lw=1.3, label=r"$D_{\mathrm{nf}}$ ($\frac{1}{2}|G|+\frac{1}{4}|G|^2$)")
    ax.plot(dts1, th["D_nf"], "o", color=NAVY, ms=3.8, mfc="white", mew=1.1)
    ax.plot(dts1, th["Sigma_12_analytic"], "--", color=BRICK, lw=1.3, label=r"$\Sigma_{1\to 2}$ ($|G|^2$)")
    ax.plot(dts1, th["Sigma_12"], "s", color=BRICK, ms=3.5, mfc="white", mew=1.1)
    ax.plot(dts1, th["A_caus_analytic"], ":", color=GREEN, lw=1.4, label=r"$A_{\mathrm{caus}}$ ($\frac{1}{2}|G|^2$)")
    ax.plot(dts1, th["A_caus"], "^", color=GREEN, ms=3.8, mfc="white", mew=1.1)
    ax.set_xlabel(r"Delay time $J\Delta t$")
    ax.set_ylabel("Choi trace distance")
    ax.set_xlim(-0.1, 4.1)
    ax.set_ylim(-0.012, 0.245)
    ax.legend(loc="upper left", bbox_to_anchor=(0.02, 0.84))
    add_panel_label(ax, "(a)")

    # (b) beta=0 FDT redline & beta=1.2 dual-wake split (L=8 OBC chaotic XXZ)
    ax = axes[0, 1]
    e2 = d22a["exp2_fdt_and_wakes"]
    dts2 = np.array(e2["dts"])
    cf = e2["configs"]
    ax.plot(dts2, cf["bond_beta1p2_hz0"]["Sigma_12"], "-", color=BRICK, label=r"bond $\Sigma_{1\to 2}$ ($\beta=1.2$)")
    ax.plot(dts2, cf["bond_beta1p2_hz0"]["A_caus"], "-", color=NAVY, label=r"bond $A_{\mathrm{caus}}$ ($\beta=1.2$)")
    ax.plot(dts2, cf["spin_beta1p2_hz0p8"]["A_caus"], "--", color=AMBER, label=r"spin $A_{\mathrm{caus}}$ ($\beta=1.2, h_z=0.8$)")
    ax.plot(dts2, cf["bond_beta0_hz0"]["D_nf"], "-.", color=GREEN, label=r"bond $D_{\mathrm{nf}}$ ($\beta=0$)")
    ax.plot(dts2, cf["bond_beta0_hz0"]["Sigma_12"], ":", color=SLATE, lw=1.3, label=r"bond $\Sigma_{1\to 2}, A_{\mathrm{caus}}$ ($\beta=0$)")
    ax.set_xlabel(r"Delay time $J\Delta t$")
    ax.set_ylabel("Choi trace distance")
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(-0.01, 0.235)
    ax.legend(loc="upper right", fontsize=7.4)
    add_panel_label(ax, "(b)")

    # (c) U(1)-blocked finite-size scaling (L = 6, 8, 10, 12 PBC chaotic XXZ)
    ax = axes[1, 0]
    e3 = d22a["exp3_finite_size_scaling"]
    Ls = np.array(e3["Ls_all"], dtype=float)
    for bkey, col, mk, lbl in [
        ("beta_1p2", NAVY, "o", r"$\beta=1.2$"),
        ("beta_0p8", BRICK, "s", r"$\beta=0.8$"),
    ]:
        by_L = e3["pbc_chaotic"][bkey]["by_L"]
        Ad = [by_L[str(int(L))]["A_diag"] for L in Ls]
        Ae = [by_L[str(int(L))]["A_ETH"] for L in Ls]
        Al = [by_L[str(int(L))]["A_lin"] for L in Ls]
        ax.loglog(Ls, Ad, mk, color=col, ms=5.5, label=rf"$A_{{\mathrm{{diag}}}}$ ({lbl})")
        ax.loglog(Ls, Ae, "--", color=col, lw=1.2, label=rf"$A_{{\mathrm{{ETH}}}}$ ({lbl})")
        ax.loglog(Ls, Al, ":", color=col, lw=1.3, label=rf"$A_{{\mathrm{{lin}}}}\simeq\mathcal{{K}}/L$ ({lbl})")
    # Reference 1/L guide
    L_ref = np.array([7.0, 12.5])
    ax.loglog(L_ref, 0.145 / L_ref, "-", color=SLATE, lw=0.9, alpha=0.7)
    ax.text(9.3, 0.0132, r"$\propto L^{-1}$", color=SLATE, fontsize=8.5)
    ax.set_xlabel(r"Chain length $L$ (PBC)")
    ax.set_ylabel(r"Permanent drift $A_{\mathrm{caus}}(\infty)$")
    ax.set_xticks([6, 8, 10, 12])
    ax.get_xaxis().set_major_formatter(mpl.ticker.ScalarFormatter())
    ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.set_xlim(5.6, 12.8)
    ax.set_ylim(0.0065, 0.048)
    ax.legend(loc="lower left", ncol=2, fontsize=6.9, columnspacing=0.8, handlelength=1.8)
    add_panel_label(ax, "(c)")

    # (d) Long-time thermalization vs integrable revivals (L=10, beta=1.2)
    ax = axes[1, 1]
    dts_l = np.array(e3["dts_long"])
    ch10 = e3["pbc_chaotic"]["beta_1p2"]["by_L"]["10"]
    xxx10 = e3["pbc_integrable"]["XXX"]["by_L"]["10"]
    xx10 = e3["pbc_integrable"]["XX"]["by_L"]["10"]
    ax.plot(dts_l, np.array(xx10["rt_A_series"]) / xx10["A_diag"], ":", color=AMBER, lw=1.2,
            label=rf"XX ($\sigma/\bar{{A}}={xx10['rt_rel_fluct']:.2f}$)")
    ax.plot(dts_l, np.array(xxx10["rt_A_series"]) / xxx10["A_diag"], "--", color=BRICK, lw=1.25,
            label=rf"Int. XXZ ($\Delta_{{\mathrm{{XXZ}}}}=2$, $\sigma/\bar{{A}}={xxx10['rt_rel_fluct']:.2f}$)")
    ax.plot(dts_l, np.array(ch10["rt_A_series"]) / ch10["A_diag"], "-o", color=NAVY, ms=3.0, lw=1.4,
            label=rf"Chaotic XXZ ($\sigma/\bar{{A}}={ch10['rt_rel_fluct']:.2f}$)")
    ax.axhline(1.0, color=SLATE, ls="-", lw=0.8, alpha=0.7)
    ax.set_xlabel(r"Long delay time $J\Delta t$ ($L=10, \beta=1.2$)")
    ax.set_ylabel(r"Normalized drift $A_{\mathrm{caus}}(\Delta t)/A_{\mathrm{diag}}$")
    ax.set_xlim(29.0, 91.0)
    ax.set_ylim(-0.05, 3.65)
    ax.legend(loc="upper right", fontsize=7.6)
    add_panel_label(ax, "(d)")

    save_dual(fig, out_dir, fig_dir, "fig_stage22a")


# ---------------------------------------------------------------------------
# Figure 22B: Zeno Firewall Cost, Anti-Zeno Catastrophe, and Rebound
# ---------------------------------------------------------------------------

def plot_stage22b(d22b: dict, out_dir: pathlib.Path, fig_dir: pathlib.Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.8))
    fig.subplots_adjust(wspace=0.32, hspace=0.28)

    dE_O1 = d22b["parameters"]["Delta_E_O1_beta1p2"]
    fg4 = d22b["exp2_firewall_scan_dt4"]["finite_gamma"]
    zi4 = d22b["exp2_firewall_scan_dt4"]["zeno_inf"]
    fg8 = d22b["exp2_firewall_scan_dt8"]["finite_gamma"]
    zi8 = d22b["exp2_firewall_scan_dt8"]["zeno_inf"]

    # Map gamma_m onto log-like axis with gamma=0 placed at 0.03 and gamma=inf at 80
    g_pos = np.array([r["gamma_m"] for r in fg4 if r["gamma_m"] > 0])
    x_pos = g_pos
    x_zero = 0.035
    x_inf = 85.0
    x_all = np.concatenate([[x_zero], x_pos, [x_inf]])
    xticks = [x_zero, 0.1, 1.0, 10.0, x_inf]
    xtick_labels = ["0", "0.1", "1", "10", r"$\infty$"]

    def stack_vals(fg_list, zi_dict, key):
        return np.array([fg_list[0][key]] + [r[key] for r in fg_list[1:]] + [zi_dict[key]])

    # (a) Causal cutoff vs Anti-Zeno self-pollution
    ax = axes[0, 0]
    sig12 = stack_vals(fg4, zi4, "Sigma_12")
    a12 = stack_vals(fg4, zi4, "A_1to2")
    am2 = stack_vals(fg4, zi4, "A_mto2")
    ax.semilogx(x_all, sig12, "-o", color=NAVY, ms=4.0, label=r"$\Sigma_{1\to 2}$ (directed signal)")
    ax.semilogx(x_all, am2, "-s", color=BRICK, ms=4.0, label=r"$A_{m\to 2}$ (firewall self-pollution)")
    ax.semilogx(x_all, a12, "--^", color=GREEN, ms=3.8, label=r"$A_{1\to 2}$ (penetrating wake)")
    ax.set_xticks(xticks)
    ax.set_xticklabels(xtick_labels)
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.set_xlabel(r"Firewall rate $\gamma_m / J$ ($\Delta t = 4$)")
    ax.set_ylabel("Choi trace distance")
    ax.set_ylim(-0.008, 0.245)
    ax.legend(loc="upper right", fontsize=7.5)
    add_panel_label(ax, "(a)", x=0.04, y=0.96)

    # (b) Thermodynamic bill: Delta E_m / Delta E_O1 and Delta S_m
    ax = axes[0, 1]
    dE_ratio = stack_vals(fg4, zi4, "Delta_E_m") / dE_O1
    dS_m = stack_vals(fg4, zi4, "Delta_S_m")
    e_cut_ratio = d22b["exp1_bond_severing_identity"]["beta_1p2"]["ratio_dE_cut_over_dE_O1"]
    s_cut = d22b["exp1_bond_severing_identity"]["beta_1p2"]["Delta_S_cut"]

    l1, = ax.semilogx(x_all, dE_ratio, "-o", color=BRICK, ms=4.0, label=r"$\Delta E_m / \Delta E_{O_1}$")
    ax.axhline(e_cut_ratio, color=BRICK, ls=":", lw=1.0, alpha=0.8)
    ax.set_xlabel(r"Firewall rate $\gamma_m / J$ ($\Delta t = 4$)")
    ax.set_ylabel(r"Firewall heating $\Delta E_m / \Delta E_{O_1}$", color=BRICK)
    ax.tick_params(axis="y", colors=BRICK)
    ax.set_ylim(-0.2, 5.95)

    ax2 = ax.twinx()
    l2, = ax2.semilogx(x_all, dS_m, "--s", color=NAVY, ms=3.8, mfc="white", label=r"$\Delta S_m$ (nat)")
    ax2.axhline(s_cut, color=NAVY, ls=":", lw=1.0, alpha=0.8)
    ax2.set_ylabel(r"Entropy cost $\Delta S_m$ (nat)", color=NAVY)
    ax2.tick_params(axis="y", direction="in", colors=NAVY)
    ax2.set_ylim(-0.08, 2.12)
    ax.set_xticks(xticks)
    ax.set_xticklabels(xtick_labels)
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax2.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.legend([l1, l2], [l1.get_label(), l2.get_label()], loc="upper right", fontsize=7.6)
    add_panel_label(ax, "(b)")

    # (c) Pre-existing correlation rebound D_nf(gamma_m)
    ax = axes[1, 0]
    dnf4 = stack_vals(fg4, zi4, "D_nf")
    dnf8 = stack_vals(fg8, zi8, "D_nf")
    ax.loglog(x_all, dnf4, "-o", color=NAVY, ms=4.2, label=r"$\Delta t = 4.0$")
    ax.loglog(x_all, dnf8, "--s", color=PLUM, ms=3.8, mfc="white", label=r"$\Delta t = 8.0$")
    ax.axhline(zi4["D_nf"], color=SLATE, ls=":", lw=0.95)
    ax.text(0.06, zi4["D_nf"] * 1.15, r"$D_{\mathrm{nf}}(\infty)$ floor", color=SLATE, fontsize=7.8)
    ax.set_xticks(xticks)
    ax.set_xticklabels(xtick_labels)
    ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax.set_xlabel(r"Firewall rate $\gamma_m / J$")
    ax.set_ylabel(r"Non-factorizability $D_{\mathrm{nf}}(\gamma_m)$")
    ax.set_ylim(1.2e-3, 0.30)
    ax.legend(loc="upper right", fontsize=7.8)
    add_panel_label(ax, "(c)", x=0.04, y=0.96)

    # (d) Exact gamma_m = inf bond-severing shockwave trajectory A_{m->2}(dt)
    ax = axes[1, 1]
    shock = d22b["exp3_zeno_shockwave_traj"]
    dts_s = np.array([r["dt"] for r in shock])
    am2_s = np.array([r["A_mto2"] for r in shock])
    dnf_s = np.array([r["D_nf"] for r in shock])
    ax.plot(dts_s, am2_s, "-", color=BRICK, lw=1.45, label=r"$A_{m\to 2}(\Delta t)$ ($\gamma_m=\infty$)")
    ax.plot(dts_s, dnf_s, "--", color=NAVY, lw=1.35, label=r"$D_{\mathrm{nf}}(\Delta t)$ ($\gamma_m=\infty$)")
    ax.set_xlabel(r"Delay time $J\Delta t$ ($\gamma_m = \infty$ Zeno cut)")
    ax.set_ylabel("Choi trace distance")
    ax.set_xlim(0.0, 8.0)
    ax.set_ylim(-0.002, 0.042)
    ax.legend(loc="upper right", fontsize=7.6)
    add_panel_label(ax, "(d)")

    save_dual(fig, out_dir, fig_dir, "fig_stage22b")


# ---------------------------------------------------------------------------
# Figure 22C: Measurement-Induced Remainder Translation
# ---------------------------------------------------------------------------

def plot_stage22c(d22c: dict, out_dir: pathlib.Path, fig_dir: pathlib.Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.8))
    fig.subplots_adjust(wspace=0.28, hspace=0.28)

    # (a) Light-cone & spatial coverage dual threshold (L=8, beta=2.0, bond)
    ax = axes[0, 0]
    e2 = d22c["exp2_lightcone_spatial"]
    dts = np.array(e2["dts"], dtype=float)
    for nm, col, ls, mk in [
        (8, NAVY, "-", "o"),
        (6, GREEN, "--", "s"),
        (4, AMBER, "-.", "^"),
        (2, SLATE, ":", "d"),
    ]:
        ys = [e2["chaotic_XXZ"][f"{t:.1f}"][str(nm)]["C_bar"] for t in dts]
        ax.plot(dts, ys, ls + mk, color=col, ms=4.0, label=rf"XXZ $N_m={nm}$")
    ys_xx = [e2["integrable_XX"][f"{t:.1f}"]["8"]["C_bar"] for t in dts]
    ax.plot(dts, ys_xx, "--v", color=BRICK, ms=3.8, mfc="white", label=r"XX $N_m=8$")

    # Annotate spacelike harvesting floor vs 563x light-cone amplification
    c0 = e2["chaotic_XXZ"]["0.0"]["8"]["C_bar"]
    ax.annotate(
        rf"Spacelike floor $4.8\times 10^{{-4}}$" + "\n" + rf"($563\times$ gain at $J\Delta t=6$)",
        xy=(0.0, c0 + 0.004), xytext=(0.35, 0.265),
        fontsize=7.3, color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.85, connectionstyle="arc3,rad=0.14"),
    )
    ax.set_xlabel(r"Delay time $J\Delta t$ ($\beta = 2.0$)")
    ax.set_ylabel(r"Translated concurrence $\bar{C}$")
    ax.set_xlim(-0.3, 10.3)
    ax.set_ylim(-0.015, 0.355)
    ax.legend(loc="upper right", fontsize=7.1, ncol=2, columnspacing=0.65, handlelength=1.6)
    add_panel_label(ax, "(a)")

    # (b) U(1) coaxial equatorial disentanglement lemma (L=8, dt=4.0, bond)
    ax = axes[0, 1]
    e1 = d22c["exp1_u1_disentanglement"]
    b_keys = ["inf", "2.0", "1.2", "0.7", "0.5"]
    x_idx = np.arange(len(b_keys))
    cz = [e1[k]["Z_all"]["C_bar"] for k in b_keys]
    cxy = [e1[k]["Z_rest_XY_56"]["C_bar"] for k in b_keys]
    cxx = [e1[k]["Z_rest_XX_56"]["C_bar"] for k in b_keys]
    cyy = [e1[k]["Z_rest_YY_56"]["C_bar"] for k in b_keys]
    cdead = [e1[k]["Z_all"]["C_dead_max"] for k in b_keys]

    ax.plot(x_idx, cz, "-o", color=NAVY, ms=5.0, label=r"Full $Z$ basis")
    ax.plot(x_idx, cxy, "--s", color=GREEN, ms=4.5, mfc="white", label=r"$Z_{\mathrm{rest}} + X_5 Y_6$")
    ax.plot(x_idx, cxx, ":^", color=BRICK, ms=4.5, label=r"$Z_{\mathrm{rest}} + X_5 X_6$ ($\equiv 0$)")
    ax.plot(x_idx, cyy, ":v", color=PLUM, ms=4.0, mfc="white", label=r"$Z_{\mathrm{rest}} + Y_5 Y_6$ ($\equiv 0$)")
    ax.plot(x_idx, cdead, "-", color=SLATE, lw=0.9, label=r"Dead kernel $C_{\mathrm{dead}}$ ($\equiv 0$)")
    ax.set_xticks(x_idx)
    ax.set_xticklabels([r"$\infty$", "2.0", "1.2", "0.7", "0.5"])
    ax.set_xlabel(r"Inverse temperature $\beta J$ ($L=8, \Delta t=4$)")
    ax.set_ylabel(r"Translated concurrence $\bar{C}$")
    ax.set_ylim(-0.02, 0.355)
    ax.legend(loc="upper right", fontsize=7.4)
    add_panel_label(ax, "(b)")

    # (c) Opposite Z <-> X basis inversion & thermal ESD (L=8, dt=4.0, N_m=8)
    ax = axes[1, 0]
    e3 = d22c["exp3_temp_sweep_and_inversion"]
    # Plot finite betas on x-axis from 0 to 4, plus inf at x=4.7
    b_fin = [0.0, 0.3, 0.5, 0.7, 0.9, 1.2, 1.6, 2.0, 2.5, 3.0, 4.0]
    x_b = np.array(b_fin + [4.75])
    bk_list = [f"{b:.1f}" for b in b_fin] + ["inf"]

    sp_Z = [e3["spin"][k]["Z"]["C_bar"] for k in bk_list]
    sp_X = [e3["spin"][k]["X"]["C_bar"] for k in bk_list]
    bd_Z = [e3["bond"][k]["Z"]["C_bar"] for k in bk_list]
    bd_X = [e3["bond"][k]["X"]["C_bar"] for k in bk_list]

    ax.plot(x_b, sp_X, "-o", color=BRICK, ms=3.8, label=r"spin $X$ basis")
    ax.plot(x_b, sp_Z, "--s", color=BRICK, ms=3.5, mfc="white", label=r"spin $Z$ basis")
    ax.plot(x_b, bd_Z, "-^", color=NAVY, ms=3.8, label=r"bond $Z$ basis")
    ax.plot(x_b, bd_X, "--d", color=NAVY, ms=3.5, mfc="white", label=r"bond $X$ basis")
    ax.axvspan(0.0, 0.3, color="#e5e8e8", alpha=0.75)
    ax.text(0.15, 0.42, "ESD", fontsize=7.5, color=SLATE, ha="center", rotation=90)
    ax.set_xticks([0.0, 1.0, 2.0, 3.0, 4.0, 4.75])
    ax.set_xticklabels(["0", "1", "2", "3", "4", r"$\infty$"])
    ax.set_xlabel(r"Inverse temperature $\beta J$ ($L=8, \Delta t=4$)")
    ax.set_ylabel(r"Translated concurrence $\bar{C}$")
    ax.set_xlim(-0.15, 5.05)
    ax.set_ylim(-0.025, 0.64)
    ax.legend(loc="upper left", bbox_to_anchor=(0.08, 0.98), fontsize=7.4)
    add_panel_label(ax, "(c)")

    # (d) Extensive communication bill & L=6,8,10 inversion at beta=0.7
    ax = axes[1, 1]
    e4 = d22c["exp4_finite_size_comm_bill"]
    Ls = np.array([6, 8, 10], dtype=float)
    keys = ["L6_d4_dt4", "L8_d4_dt4", "L10_d4_dt4"]
    H_tot = np.array([e4[k]["by_beta"]["0.7"]["Z"]["H_K_bits"] for k in keys])
    H_per = np.array([e4[k]["by_beta"]["0.7"]["Z"]["H_K_per_site"] for k in keys])
    CZ_07 = np.array([e4[k]["by_beta"]["0.7"]["Z"]["C_bar"] for k in keys])
    CX_07 = np.array([e4[k]["by_beta"]["0.7"]["X"]["C_bar"] for k in keys])

    l1, = ax.plot(Ls, H_tot, "-o", color=NAVY, ms=5.0, label=r"$H_Z(K)$ (total bits)")
    l2, = ax.plot(Ls, H_per, "--s", color=GREEN, ms=4.5, mfc="white", label=r"$H_Z(K)/L$ (bit/site)")
    ax.set_xticks([6, 8, 10])
    ax.set_xlabel(r"Chain length $L$ ($d=4, \Delta t=4, \beta=0.7$)")
    ax.set_ylabel(r"Classical communication bill (bits)", color=NAVY)
    ax.tick_params(axis="y", colors=NAVY)
    ax.set_xlim(5.5, 10.5)
    ax.set_ylim(0.0, 12.2)

    ax2 = ax.twinx()
    l3, = ax2.plot(Ls, CZ_07 * 1e3, ":^", color=SLATE, ms=4.5, label=r"$\bar{C}_Z \times 10^3$")
    l4, = ax2.plot(Ls, CX_07 * 1e3, "-.d", color=BRICK, ms=4.5, label=r"$\bar{C}_X \times 10^3$")
    ax2.set_ylabel(r"Translated concurrence $\bar{C}\times 10^3$", color=BRICK)
    ax2.tick_params(axis="y", direction="in", colors=BRICK)
    ax2.set_ylim(-2.5, 52.0)
    lines = [l1, l2, l3, l4]
    ax.legend(lines, [l.get_label() for l in lines], loc="upper right", ncol=2, fontsize=7.0, columnspacing=0.7)
    add_panel_label(ax, "(d)")

    save_dual(fig, out_dir, fig_dir, "fig_stage22c")


def main() -> int:
    configure_pra_style()
    root = pathlib.Path(__file__).resolve().parent
    res_dir = root / "results_stage22"
    fig_dir = root / "papers" / "shared_medium" / "figures"

    d22a = json.loads((res_dir / "stage22a_causal_asymmetry_eth.json").read_text(encoding="utf-8"))
    d22b = json.loads((res_dir / "stage22b_zeno_firewall_cost.json").read_text(encoding="utf-8"))
    d22c = json.loads((res_dir / "stage22c_remainder_translation.json").read_text(encoding="utf-8"))

    for tag, d in [("22A", d22a), ("22B", d22b), ("22C", d22c)]:
        if not d.get("kill_criteria", {}).get("ALL_PASS", False):
            raise RuntimeError(f"Refusing to plot: Stage {tag} ALL_PASS is not True!")

    plot_stage22a(d22a, res_dir, fig_dir)
    plot_stage22b(d22b, res_dir, fig_dir)
    plot_stage22c(d22c, res_dir, fig_dir)

    print("Generated fig_stage22a.{pdf,png}, fig_stage22b.{pdf,png}, fig_stage22c.{pdf,png} "
          f"in {res_dir} and {fig_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
