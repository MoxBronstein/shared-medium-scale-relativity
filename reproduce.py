#!/usr/bin/env python3
"""
One-click verification and end-to-end reproduction driver for Paper 3:
Shared-Medium Scale Relativity: Causal Asymmetry, Zeno Firewalls, and
Measurement-Induced Remainder Translation.

Modes:
  python reproduce.py --verify-only   (default, < 1 s): verifies all 3 locked
      JSON datasets (15/15 Kill Criteria ALL_PASS == True), 2 preserved failure
      audit logs (*_v1_failed.json, ALL_PASS == False), 3 publication figures
      (PDF + 300-dpi PNG), bilingual preprints (EN & ZH PDFs + clean .tex),
      and key physical cross-checks.
  python reproduce.py --full          (~1 min): re-runs all three deterministic
      simulation scripts (22A -> 22B -> 22C) and plot_stage22_figures.py from
      scratch, then executes the full verification suite.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

VERIFIED_JSONS = [
    ("22A", 5, ROOT / "results_stage22" / "stage22a_causal_asymmetry_eth.json"),
    ("22B", 5, ROOT / "results_stage22" / "stage22b_zeno_firewall_cost.json"),
    ("22C", 5, ROOT / "results_stage22" / "stage22c_remainder_translation.json"),
]

FAILED_AUDIT_LOGS = [
    ROOT / "results_stage22" / "stage22b_zeno_firewall_cost_v1_failed.json",
    ROOT / "results_stage22" / "stage22c_remainder_translation_v1_failed.json",
]

FIGURES_DIR = ROOT / "papers" / "shared_medium" / "figures"
FIGURE_STEMS = ["fig_stage22a", "fig_stage22b", "fig_stage22c"]

MANUSCRIPT_DIR = ROOT / "papers" / "shared_medium"
PREPRINT_STEMS = ["manuscript_en", "manuscript_zh"]

FULL_PIPELINE_SCRIPTS = [
    ROOT / "sim_stage22a_causal_asymmetry_eth.py",
    ROOT / "sim_stage22b_zeno_firewall_cost.py",
    ROOT / "sim_stage22c_remainder_translation.py",
    ROOT / "plot_stage22_figures.py",
]


def load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing required JSON file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def run_full_pipeline() -> None:
    print("=" * 92)
    print("Paper 3 Full Deterministic Regeneration (22A -> 22B -> 22C -> Figures)")
    print("=" * 92)
    t0 = time.perf_counter()
    for script in FULL_PIPELINE_SCRIPTS:
        if not script.exists():
            raise FileNotFoundError(f"Missing script: {script}")
        print(f"\n>>> Running {script.name} ...")
        s0 = time.perf_counter()
        proc = subprocess.run([sys.executable, str(script)], cwd=str(ROOT))
        if proc.returncode != 0:
            raise RuntimeError(f"{script.name} exited with code {proc.returncode}")
        print(f"<<< Completed {script.name} in {time.perf_counter() - s0:.2f}s")
    print(f"\nTotal regeneration elapsed: {time.perf_counter() - t0:.2f}s\n")


def verify_all() -> None:
    t0 = time.perf_counter()
    errors: list[str] = []
    loaded: dict[str, dict] = {}

    print("=" * 92)
    print("Paper 3 Machine Self-Check & Asset Verification (--verify-only)")
    print("=" * 92)

    # 1. Verified Simulation JSONs (15/15 Kill Criteria)
    print("\n[1/5] Verified Simulation JSONs (15/15 Kill Criteria, ALL_PASS == True):")
    total_kcs = 0
    for tag, expected_n, path in VERIFIED_JSONS:
        try:
            data = load_json(path)
            loaded[tag] = data
            kcs = data.get("kill_criteria", {})
            all_pass = kcs.get("ALL_PASS") is True
            bool_kcs = {k: v for k, v in kcs.items() if k != "ALL_PASS" and isinstance(v, bool)}
            n_passed = sum(1 for v in bool_kcs.values() if v is True)
            n_total = len(bool_kcs)
            total_kcs += n_passed
            if not all_pass or n_passed != expected_n or n_total != expected_n:
                errors.append(
                    f"{tag}: expected {expected_n}/{expected_n} ALL_PASS=True, "
                    f"got {n_passed}/{n_total} ALL_PASS={all_pass}"
                )
                status = "FAIL"
            else:
                status = "PASS"
            rel = path.relative_to(ROOT)
            det = kcs.get("details", {})
            if tag == "22A":
                summary = (
                    f"xx_err={det['max_xx_analytic_err']:.2e}, "
                    f"rev={det['global_max_reverse_causality']:.2e}, "
                    f"D_nf(b0)={det['beta0_bond_peak_D_nf']:.4f}, "
                    f"ETH_L12={det['eth_1_over_L']['beta_1p2']['rel_err_ETH_L12']*100:.2f}%"
                )
            elif tag == "22B":
                summary = (
                    f"cut_err={det['max_bond_severing_identity_err']:.2e}, "
                    f"antiZeno={det['max_A_mto2_over_A_1to2_g0']:.2f}x, "
                    f"rebound={det['min_mid_D_nf']:.5f}->{det['zeno_inf_D_nf']:.5f}, "
                    f"halv={det['g16_halving_max_diff']:.2e}"
                )
            else:
                summary = (
                    f"no_sig={det['global_max_no_sig_err']:.2e}, "
                    f"amp={det['lightcone_amplification_dt6_over_dt0']:.1f}x, "
                    f"inv={det['spin_beta1p2_CZ_over_CX']:.2f}x/{det['bond_beta0p7_CX_over_CZ']:.2f}x, "
                    f"H_spread={det['H_Z_per_site_spread']:.4f}"
                )
            print(f"  [{status}] {tag} ({n_passed}/{expected_n}) | {str(rel):<52} | {summary}")
        except Exception as exc:
            errors.append(f"{tag}: {exc}")
            print(f"  [FAIL] {tag} | {exc}")

    # 2. Key physical numerical cross-checks
    print("\n[2/5] Independent Physical Numerical Cross-Checks:")
    try:
        d22a = loaded["22A"]["kill_criteria"]["details"]
        d22b = loaded["22B"]["kill_criteria"]["details"]
        d22c = loaded["22C"]["kill_criteria"]["details"]
        checks = [
            ("22A XX analytic error < 1e-13", d22a["max_xx_analytic_err"] < 1e-13, f"{d22a['max_xx_analytic_err']:.2e}"),
            ("22A reverse causality <= 1e-14", d22a["global_max_reverse_causality"] <= 1e-14, f"{d22a['global_max_reverse_causality']:.2e}"),
            ("22B bond-severing error < 1e-13", d22b["max_bond_severing_identity_err"] < 1e-13, f"{d22b['max_bond_severing_identity_err']:.2e}"),
            ("22B anti-Zeno self-contamination > 10x", d22b["max_A_mto2_over_A_1to2_g0"] > 10.0, f"{d22b['max_A_mto2_over_A_1to2_g0']:.2f}x"),
            ("22C no-signaling averaging error < 1e-14", d22c["global_max_no_sig_err"] < 1e-14, f"{d22c['global_max_no_sig_err']:.2e}"),
            ("22C light-cone amplification > 500x", d22c["lightcone_amplification_dt6_over_dt0"] > 500.0, f"{d22c['lightcone_amplification_dt6_over_dt0']:.1f}x"),
            ("22C extensive comm bill spread < 0.03", d22c["H_Z_per_site_spread"] < 0.03, f"{d22c['H_Z_per_site_spread']:.4f} bit/site"),
        ]
        for label, ok, val in checks:
            if not ok:
                errors.append(f"Cross-check failed: {label} (got {val})")
            print(f"  [{'PASS' if ok else 'FAIL'}] {label:<44} ({val})")
    except Exception as exc:
        errors.append(f"Cross-check exception: {exc}")
        print(f"  [FAIL] Cross-check exception: {exc}")

    # 3. Preserved Historical Failure Audit Logs
    print("\n[3/5] Preserved Historical Failure Audit Logs (*_v1_failed.json):")
    for path in FAILED_AUDIT_LOGS:
        try:
            data = load_json(path)
            all_pass = data.get("kill_criteria", {}).get("ALL_PASS")
            if all_pass is not False:
                errors.append(f"Failure audit log {path.name} has ALL_PASS={all_pass} (expected False)")
                status = "FAIL"
            else:
                status = "OK"
            size_b = path.stat().st_size
            print(f"  [{status:<4}] {str(path.relative_to(ROOT)):<58} ({size_b:6d} B, ALL_PASS={all_pass})")
        except Exception as exc:
            errors.append(f"Failure log {path.name}: {exc}")
            print(f"  [FAIL] {path.name}: {exc}")

    # 4. Publication Figures (PDF + 300-dpi PNG)
    print("\n[4/5] Publication-Grade Vector Figures (PDF + 300-dpi PNG):")
    fig_count = 0
    for stem in FIGURE_STEMS:
        for ext in (".pdf", ".png"):
            fpath = FIGURES_DIR / f"{stem}{ext}"
            if not fpath.exists() or fpath.stat().st_size == 0:
                errors.append(f"Missing or empty figure: {fpath}")
                print(f"  [FAIL] Missing or empty: {fpath.relative_to(ROOT)}")
            else:
                fig_count += 1
    if fig_count == len(FIGURE_STEMS) * 2:
        print(f"  [OK]   All {fig_count} figure files ({len(FIGURE_STEMS)} vector PDFs + {len(FIGURE_STEMS)} PNG previews) present and non-empty.")

    # 5. Bilingual Preprints (PDF non-empty & clean .tex with zero VERIFY-BEFORE-TAG)
    print("\n[5/5] Frozen Bilingual Preprints (EN & ZH PDFs + Clean LaTeX Sources):")
    for stem in PREPRINT_STEMS:
        pdf_path = MANUSCRIPT_DIR / f"{stem}.pdf"
        tex_path = MANUSCRIPT_DIR / f"{stem}.tex"
        if not pdf_path.exists() or pdf_path.stat().st_size == 0:
            errors.append(f"Missing or empty preprint PDF: {pdf_path}")
            print(f"  [FAIL] Missing or empty: {pdf_path.relative_to(ROOT)}")
        else:
            print(f"  [OK]   {str(pdf_path.relative_to(ROOT)):<58} ({pdf_path.stat().st_size:7d} B)")
        if not tex_path.exists():
            errors.append(f"Missing preprint source: {tex_path}")
            print(f"  [FAIL] Missing source: {tex_path.relative_to(ROOT)}")
        else:
            tex_text = tex_path.read_text(encoding="utf-8")
            if "VERIFY-BEFORE-TAG" in tex_text:
                errors.append(f"Found leftover VERIFY-BEFORE-TAG marker in {tex_path.name}")
                print(f"  [FAIL] Leftover VERIFY-BEFORE-TAG in {tex_path.name}")
            else:
                print(f"  [OK]   {str(tex_path.relative_to(ROOT)):<58} (0 VERIFY-BEFORE-TAG markers)")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 92)
    if errors:
        print(f"VERIFICATION FAILED ({len(errors)} issue(s)) in {elapsed:.3f}s:")
        for err in errors:
            print(f"  - {err}")
        print("=" * 92)
        sys.exit(1)
    else:
        print(
            f"ALL PAPER 3 VERIFICATION CHECKS PASSED "
            f"({total_kcs}/15 KCs, 3/3 ALL_PASS, 2/2 audit logs, 6/6 figs, 2/2 PDFs) in {elapsed:.3f}s."
        )
        print("=" * 92)


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify or regenerate Paper 3 assets.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--verify-only",
        action="store_true",
        default=True,
        help="Verify archived JSONs, audit logs, figures, and preprints (< 1 s; default).",
    )
    group.add_argument(
        "--full",
        action="store_true",
        help="Re-run all three simulation scripts and figure generation, then verify.",
    )
    args = parser.parse_args()
    if args.full:
        run_full_pipeline()
    verify_all()


if __name__ == "__main__":
    main()
