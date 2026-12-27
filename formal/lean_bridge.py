#!/usr/bin/env python3
"""Zero-dependency Lean 4 verification bridge for skill/math-formalizer.

Uses only the Python standard library and never hardcodes platform drive paths.
Pass the target Lean/Mathlib starter project via --lean-dir or LEAN_STARTER_ROOT.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

DEFAULT_TIMEOUT_SEC = 180
MAX_DIAGNOSTICS = 20
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

# Match Lean compiler diagnostic headers such as:
#   MathlibStarter/Foo.lean:12:4: error: ...
#   MathlibStarter/Foo.lean:12:4: warning: declaration uses 'sorry'
#   MathlibStarter/Foo.lean:12:0: info: 'thm' depends on axioms: [...]
_DIAG_RE = re.compile(
    r"^(?P<file>.*?):(?P<line>\d+):(?P<col>\d+):\s*(?P<severity>error|warning|info)(?:\([^)]*\))?:\s*(?P<message>.*)$"
)
_USES_SORRY_RE = re.compile(r"uses\s+['`]sorry['`]", re.IGNORECASE)
_AXIOMS_DEPENDS_RE = re.compile(
    r"'?(?P<name>[^'\s]+)'?\s+depends on axioms:\s*\[(?P<axioms>[^\]]*)\]"
)
_AXIOMS_NONE_RE = re.compile(
    r"'?(?P<name>[^'\s]+)'?\s+does not depend on any axioms"
)
_CUSTOM_AXIOM_RE = re.compile(
    r"^\s*(?:(?:noncomputable|private|protected)\s+)*axiom\s+(?P<name>[A-Za-z_][A-Za-z0-9_'.]*)"
)
_SORRY_TOKEN_RE = re.compile(r"\bsorry\b")


def strip_lean_comments_and_strings(source: str) -> str:
    """Strip Lean line comments (--), nested block comments (/- -/), and string literals."""
    out: list[str] = []
    i = 0
    n = len(source)
    block_depth = 0
    in_string = False

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                i += 2
                continue
            if ch == "-" and nxt == "/":
                block_depth -= 1
                i += 2
                continue
            if ch == "\n":
                out.append("\n")
            i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_string = False
            elif ch == "\n":
                out.append("\n")
            i += 1
            continue

        if ch == "-" and nxt == "-":
            while i < n and source[i] != "\n":
                i += 1
            continue
        if ch == "/" and nxt == "-":
            block_depth = 1
            i += 2
            continue
        if ch == '"':
            in_string = True
            out.append('""')
            i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def scan_source_markers(source: str) -> dict[str, Any]:
    """Scan cleaned Lean source for `sorry` tokens and custom `axiom` declarations."""
    cleaned = strip_lean_comments_and_strings(source)
    source_sorry_count = len(_SORRY_TOKEN_RE.findall(cleaned))
    custom_axioms: list[str] = []
    for line in cleaned.splitlines():
        m = _CUSTOM_AXIOM_RE.match(line)
        if m:
            custom_axioms.append(m.group("name"))
    return {
        "source_sorry_count": source_sorry_count,
        "custom_axioms": custom_axioms,
        "custom_axiom_count": len(custom_axioms),
    }


def compute_disallowed_axioms(axioms_reported: dict[str, list[str]]) -> dict[str, list[str]]:
    """Return mapping of theorem names to any reported axioms outside ALLOWED_AXIOMS."""
    disallowed: dict[str, list[str]] = {}
    for thm_name, ax_list in axioms_reported.items():
        bad = [ax for ax in ax_list if ax not in ALLOWED_AXIOMS]
        if bad:
            disallowed[thm_name] = bad
    return disallowed


def evaluate_verified_zero_sorry(
    exit_code: int,
    error_count: int,
    sorry_count: int,
    custom_axiom_count: int,
    disallowed_axioms: dict[str, list[str]],
) -> bool:
    """Strict gate: zero errors, zero sorry, zero custom axioms, zero disallowed axioms."""
    return (
        exit_code == 0
        and error_count == 0
        and sorry_count == 0
        and custom_axiom_count == 0
        and len(disallowed_axioms) == 0
    )


def _record_axioms(text: str, axioms_reported: dict[str, list[str]]) -> bool:
    """Extract '#print axioms' results from a line (single-line or joined multi-line)."""
    am = _AXIOMS_DEPENDS_RE.search(text)
    if am:
        raw_ax = am.group("axioms").strip()
        ax_list = [a.strip() for a in raw_ax.split(",") if a.strip()]
        axioms_reported[am.group("name")] = ax_list
        return True
    nm = _AXIOMS_NONE_RE.search(text)
    if nm:
        axioms_reported[nm.group("name")] = []
        return True
    return False


def parse_lean_output(output: str, source: str = "") -> dict[str, Any]:
    """Parse Lean stdout/stderr plus optional source text into structured metrics."""
    lines = output.splitlines()
    diagnostics: list[dict[str, Any]] = []
    error_count = 0
    warning_count = 0
    compiler_sorry_count = 0
    axioms_reported: dict[str, list[str]] = {}

    last_diag_idx: int | None = None
    pending_axiom_buf: str | None = None

    for line in lines:
        m = _DIAG_RE.match(line)
        if m:
            pending_axiom_buf = None
            sev = m.group("severity")
            msg = m.group("message").strip()
            line_no = int(m.group("line"))
            col_no = int(m.group("col"))
            if sev == "error":
                error_count += 1
                last_diag_idx = None
                if len(diagnostics) < MAX_DIAGNOSTICS:
                    diagnostics.append(
                        {
                            "severity": sev,
                            "line": line_no,
                            "col": col_no,
                            "message": msg,
                        }
                    )
                    last_diag_idx = len(diagnostics) - 1
            elif sev == "warning":
                warning_count += 1
                if _USES_SORRY_RE.search(msg):
                    compiler_sorry_count += 1
                last_diag_idx = None
                if len(diagnostics) < MAX_DIAGNOSTICS:
                    diagnostics.append(
                        {
                            "severity": sev,
                            "line": line_no,
                            "col": col_no,
                            "message": msg,
                        }
                    )
                    last_diag_idx = len(diagnostics) - 1
            elif sev == "info":
                last_diag_idx = None
                if not _record_axioms(msg, axioms_reported):
                    if "depends on axioms: [" in msg and "]" not in msg:
                        pending_axiom_buf = msg
            continue

        # Handle multi-line '#print axioms' continuations
        if pending_axiom_buf is not None:
            pending_axiom_buf = f"{pending_axiom_buf} {line.strip()}"
            if "]" in line:
                _record_axioms(pending_axiom_buf, axioms_reported)
                pending_axiom_buf = None
            continue

        # Fallback: capture '#print axioms' output even without file:line:col prefix
        if _record_axioms(line, axioms_reported):
            last_diag_idx = None
            continue
        if "depends on axioms: [" in line and "]" not in line:
            pending_axiom_buf = line.strip()
            last_diag_idx = None
            continue

        if _USES_SORRY_RE.search(line):
            compiler_sorry_count += 1

        # Concatenate continuation lines onto the previous diagnostic message
        stripped = line.strip()
        if stripped and last_diag_idx is not None:
            prev_msg = diagnostics[last_diag_idx]["message"]
            diagnostics[last_diag_idx]["message"] = (
                f"{prev_msg}\n{stripped}" if prev_msg else stripped
            )

    markers = scan_source_markers(source) if source else {
        "source_sorry_count": 0,
        "custom_axioms": [],
        "custom_axiom_count": 0,
    }
    sorry_count = max(compiler_sorry_count, markers["source_sorry_count"])
    disallowed_axioms = compute_disallowed_axioms(axioms_reported)

    return {
        "error_count": error_count,
        "warning_count": warning_count,
        "compiler_sorry_count": compiler_sorry_count,
        "source_sorry_count": markers["source_sorry_count"],
        "sorry_count": sorry_count,
        "custom_axioms": markers["custom_axioms"],
        "custom_axiom_count": markers["custom_axiom_count"],
        "axioms_reported": axioms_reported,
        "disallowed_axioms": disallowed_axioms,
        "diagnostics": diagnostics,
    }


def sanitize_stem(stem: str) -> str:
    """Convert a filename stem into a safe Lean module name suffix."""
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", stem)
    if not cleaned:
        return "Proof"
    return cleaned


def resolve_lean_dir(cli_lean_dir: str | None) -> Path:
    """Resolve Lean starter root from CLI flag or LEAN_STARTER_ROOT env var."""
    raw = cli_lean_dir or os.environ.get("LEAN_STARTER_ROOT", "")
    if not raw or not raw.strip():
        raise ValueError(
            "Missing Lean project directory: pass --lean-dir <path> or set LEAN_STARTER_ROOT."
        )
    lean_dir = Path(raw).expanduser().resolve()
    if not lean_dir.is_dir():
        raise FileNotFoundError(f"Lean project directory does not exist: {lean_dir}")
    if not (lean_dir / "MathlibStarter").is_dir():
        raise FileNotFoundError(
            f"Expected 'MathlibStarter' subdirectory inside Lean project: {lean_dir}"
        )
    return lean_dir


def detect_lean_version(lean_dir: Path, lake_exe: str) -> str:
    """Query Lean version inside the target project directory."""
    try:
        proc = subprocess.run(
            [lake_exe, "env", "lean", "--version"],
            cwd=str(lean_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        text = (proc.stdout or proc.stderr or "").strip()
        if text:
            return text.splitlines()[0].strip()
    except Exception:
        pass
    return "unknown"


def verify_proof(
    proof_file: Path,
    lean_dir: Path,
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
    keep_temp: bool = False,
) -> tuple[dict[str, Any], Path]:
    """Copy proof file into MathlibStarter, run lake env lean, emit .verify.json receipt."""
    if not proof_file.is_file():
        raise FileNotFoundError(f"Proof file does not exist: {proof_file}")

    source_text = proof_file.read_text(encoding="utf-8")
    safe_stem = sanitize_stem(proof_file.stem)
    rel_target = Path("MathlibStarter") / f"FormalizerCheck_{safe_stem}.lean"
    temp_target = lean_dir / rel_target
    receipt_path = proof_file.with_name(f"{proof_file.stem}.verify.json")

    lake_exe = shutil.which("lake") or "lake"
    lean_version = detect_lean_version(lean_dir, lake_exe)

    start_time = time.monotonic()
    timed_out = False
    exit_code = -1
    combined_output = ""

    try:
        shutil.copyfile(proof_file, temp_target)
        try:
            proc = subprocess.run(
                [lake_exe, "env", "lean", str(rel_target).replace("\\", "/")],
                cwd=str(lean_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
            exit_code = proc.returncode
            combined_output = "\n".join(
                part for part in (proc.stdout, proc.stderr) if part
            )
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            exit_code = 124
            stdout_part = exc.stdout if isinstance(exc.stdout, str) else ""
            stderr_part = exc.stderr if isinstance(exc.stderr, str) else ""
            combined_output = "\n".join(
                part for part in (stdout_part, stderr_part, f"Timeout after {timeout_sec}s") if part
            )
    finally:
        if not keep_temp and temp_target.exists():
            try:
                temp_target.unlink()
            except OSError:
                pass

    elapsed_sec = round(time.monotonic() - start_time, 3)
    parsed = parse_lean_output(combined_output, source=source_text)

    if timed_out and len(parsed["diagnostics"]) < MAX_DIAGNOSTICS:
        parsed["error_count"] += 1
        parsed["diagnostics"].append(
            {
                "severity": "error",
                "line": 0,
                "col": 0,
                "message": f"lake env lean timed out after {timeout_sec}s",
            }
        )

    verified_zero_sorry = evaluate_verified_zero_sorry(
        exit_code=exit_code,
        error_count=parsed["error_count"],
        sorry_count=parsed["sorry_count"],
        custom_axiom_count=parsed["custom_axiom_count"],
        disallowed_axioms=parsed["disallowed_axioms"],
    )

    receipt: dict[str, Any] = {
        "lean_version": lean_version,
        "file": proof_file.name,
        "exit_code": exit_code,
        "elapsed_sec": elapsed_sec,
        "error_count": parsed["error_count"],
        "warning_count": parsed["warning_count"],
        "sorry_count": parsed["sorry_count"],
        "custom_axiom_count": parsed["custom_axiom_count"],
        "axioms_reported": parsed["axioms_reported"],
        "disallowed_axioms": parsed["disallowed_axioms"],
        "verified_zero_sorry": verified_zero_sorry,
        "diagnostics": parsed["diagnostics"],
    }

    receipt_path.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return receipt, receipt_path


def run_selftest() -> int:
    """Offline self-test; does not require LEAN_STARTER_ROOT or Lean installed."""
    checks: list[dict[str, Any]] = []

    # 1. Parser test: error + sorry warning + #print axioms
    sample_output = "\n".join(
        [
            "MathlibStarter/Sample.lean:10:2: error: type mismatch",
            "MathlibStarter/Sample.lean:14:8: warning: declaration uses 'sorry'",
            "MathlibStarter/Sample.lean:18:0: info: 'demo_thm' depends on axioms: [propext, Classical.choice, Quot.sound]",
            "MathlibStarter/Sample.lean:19:0: info: 'pure_thm' does not depend on any axioms",
        ]
    )
    sample_src = "\n".join(
        [
            "-- comment with sorry and axiom fake_comment",
            "/- block comment with sorry and axiom fake_block -/",
            "axiom user_extra_ax : True",
            "theorem demo_thm : True := by sorry",
            'def label : String := "sorry axiom fake_str"',
        ]
    )
    parsed = parse_lean_output(sample_output, source=sample_src)
    assert parsed["error_count"] == 1, f"expected 1 error, got {parsed['error_count']}"
    assert parsed["warning_count"] == 1, f"expected 1 warning, got {parsed['warning_count']}"
    assert parsed["compiler_sorry_count"] == 1, "expected 1 compiler sorry"
    assert parsed["source_sorry_count"] == 1, "expected 1 source sorry"
    assert parsed["sorry_count"] == 1, "expected sorry_count == 1"
    assert parsed["custom_axioms"] == ["user_extra_ax"], f"unexpected axioms: {parsed['custom_axioms']}"
    assert parsed["custom_axiom_count"] == 1, "expected 1 custom axiom"
    assert parsed["axioms_reported"]["demo_thm"] == [
        "propext",
        "Classical.choice",
        "Quot.sound",
    ]
    assert parsed["axioms_reported"]["pure_thm"] == []
    checks.append({"name": "parse_error_sorry_axiom_and_print_axioms", "passed": True})

    # 2. Clean source with zero sorry and zero custom axioms
    clean_out = (
        "MathlibStarter/Clean.lean:12:0: info: 'clean_thm' depends on axioms: [propext, Quot.sound]\n"
    )
    clean_src = "theorem clean_thm : 1 + 1 = 2 := by rfl\n#print axioms clean_thm\n"
    clean_parsed = parse_lean_output(clean_out, source=clean_src)
    assert clean_parsed["error_count"] == 0
    assert clean_parsed["warning_count"] == 0
    assert clean_parsed["sorry_count"] == 0
    assert clean_parsed["custom_axiom_count"] == 0
    assert clean_parsed["axioms_reported"]["clean_thm"] == ["propext", "Quot.sound"]
    assert clean_parsed["disallowed_axioms"] == {}
    assert evaluate_verified_zero_sorry(0, 0, 0, 0, clean_parsed["disallowed_axioms"]) is True
    checks.append({"name": "parse_clean_zero_sorry", "passed": True})

    # 2b. Disallowed axioms (native_decide / sorryAx) must fail verified_zero_sorry
    bad_ax_out = "\n".join(
        [
            "MathlibStarter/Bad.lean:5:0: info: 'native_thm' depends on axioms: [propext, Lean.ofReduceBool]",
            "MathlibStarter/Bad.lean:6:0: info: 'sneaky_thm' depends on axioms: [propext,",
            " sorryAx,",
            " Quot.sound]",
        ]
    )
    bad_ax_parsed = parse_lean_output(bad_ax_out, source="theorem native_thm : True := trivial\n")
    assert bad_ax_parsed["disallowed_axioms"] == {
        "native_thm": ["Lean.ofReduceBool"],
        "sneaky_thm": ["sorryAx"],
    }, f"unexpected disallowed_axioms: {bad_ax_parsed['disallowed_axioms']}"
    assert evaluate_verified_zero_sorry(0, 0, 0, 0, bad_ax_parsed["disallowed_axioms"]) is False
    checks.append({"name": "reject_disallowed_axioms", "passed": True})

    # 2c. Multi-line diagnostic continuation concatenation
    multiline_out = "\n".join(
        [
            "MathlibStarter/Ml.lean:1:0: warning:",
            "  first detail line",
            "  second detail line",
            "MathlibStarter/Ml.lean:4:2: error: type mismatch",
            "  expected Nat",
            "  got String",
        ]
    )
    ml_parsed = parse_lean_output(multiline_out)
    assert ml_parsed["diagnostics"][0]["message"] == "first detail line\nsecond detail line", (
        f"unexpected msg0: {ml_parsed['diagnostics'][0]['message']!r}"
    )
    assert ml_parsed["diagnostics"][1]["message"] == "type mismatch\nexpected Nat\ngot String", (
        f"unexpected msg1: {ml_parsed['diagnostics'][1]['message']!r}"
    )
    checks.append({"name": "parse_multiline_diagnostics", "passed": True})

    # 3. Missing --lean-dir / LEAN_STARTER_ROOT produces clear ValueError & CLI exit code 2
    old_env = os.environ.pop("LEAN_STARTER_ROOT", None)
    try:
        raised = False
        try:
            resolve_lean_dir(None)
        except ValueError as exc:
            raised = "LEAN_STARTER_ROOT" in str(exc) and "--lean-dir" in str(exc)
        assert raised, "expected ValueError mentioning --lean-dir and LEAN_STARTER_ROOT"

        with tempfile.NamedTemporaryFile(suffix=".lean", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(b"theorem t : True := trivial\n")
        try:
            proc = subprocess.run(
                [sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "verify", str(tmp_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={k: v for k, v in os.environ.items() if k != "LEAN_STARTER_ROOT"},
                timeout=15,
            )
            assert proc.returncode == 2, f"expected exit code 2, got {proc.returncode}"
            assert "LEAN_STARTER_ROOT" in (proc.stderr + proc.stdout)
        finally:
            tmp_path.unlink(missing_ok=True)
    finally:
        if old_env is not None:
            os.environ["LEAN_STARTER_ROOT"] = old_env
    checks.append({"name": "missing_lean_dir_clear_error", "passed": True})

    # 4. Sanitize stem produces safe Lean identifier fragment
    assert sanitize_stem("my-proof.v1") == "my_proof_v1"
    checks.append({"name": "sanitize_stem", "passed": True})

    summary = {
        "tool": "lean_bridge",
        "selftest": "ok",
        "passed": len(checks),
        "total": len(checks),
        "checks": checks,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lean_bridge.py",
        description="Zero-dependency Lean 4 verification bridge for math-formalizer.",
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Run offline parser and CLI error-handling self-test.",
    )
    subparsers = parser.add_subparsers(dest="command")

    verify_p = subparsers.add_parser(
        "verify",
        help="Verify a single Lean 4 proof file via lake env lean.",
    )
    verify_p.add_argument("proof_file", help="Path to the .lean proof file.")
    verify_p.add_argument(
        "--lean-dir",
        default=None,
        help="Path to the Lean/Mathlib starter project (fallback: LEAN_STARTER_ROOT).",
    )
    verify_p.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SEC,
        help=f"Timeout in seconds for lake env lean (default: {DEFAULT_TIMEOUT_SEC}).",
    )
    verify_p.add_argument(
        "--keep-temp",
        action="store_true",
        help="Keep the temporary FormalizerCheck_<stem>.lean copy in MathlibStarter/.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if args.command == "verify":
        try:
            lean_dir = resolve_lean_dir(args.lean_dir)
        except (ValueError, FileNotFoundError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

        proof_file = Path(args.proof_file).expanduser().resolve()
        try:
            receipt, receipt_path = verify_proof(
                proof_file=proof_file,
                lean_dir=lean_dir,
                timeout_sec=args.timeout,
                keep_temp=args.keep_temp,
            )
        except FileNotFoundError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

        print(
            json.dumps(
                {
                    "receipt": str(receipt_path),
                    "exit_code": receipt["exit_code"],
                    "elapsed_sec": receipt["elapsed_sec"],
                    "error_count": receipt["error_count"],
                    "warning_count": receipt["warning_count"],
                    "sorry_count": receipt["sorry_count"],
                    "custom_axiom_count": receipt["custom_axiom_count"],
                    "verified_zero_sorry": receipt["verified_zero_sorry"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if receipt["exit_code"] == 0 else (receipt["exit_code"] or 1)

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
