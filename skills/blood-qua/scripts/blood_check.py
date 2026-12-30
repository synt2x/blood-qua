#!/usr/bin/env python3
"""Run a Blood quality gate: blood check, blood test, and optional build.

Cross-platform (Windows / Linux / macOS), needs only Python 3.9+ and the `blood`
toolchain in PATH. Prints a compact summary; full output is shown only when a
step fails (or with --verbose).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field


@dataclass
class Result:
    label: str
    cmd: list[str]
    returncode: int
    seconds: float
    output: str = field(repr=False)
    skipped: bool = False


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Run blood check/test (and optional build), then print a summary.",
    )
    p.add_argument("--no-check", action="store_true", help="Skip `blood check`.")
    p.add_argument("--no-test", action="store_true", help="Skip `blood test`.")
    p.add_argument(
        "--build",
        metavar="ENTRY",
        help="Also run `blood build ENTRY -o OUT` (entry module, e.g. blood_files.main).",
    )
    p.add_argument(
        "--out",
        default=None,
        help="Output path for --build (default: dist/<entry-last-segment>).",
    )
    p.add_argument(
        "--fmt",
        action="store_true",
        help="Try `blood fmt --check` first (skipped with a note if unsupported).",
    )
    p.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show full output of every step, not only failures.",
    )
    return p.parse_args(argv)


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    # keep output stable/readable across platforms
    env.setdefault("NO_COLOR", "1")
    return env


def run_step(label: str, cmd: list[str], *, env: dict[str, str], verbose: bool, allow_missing_cmd: bool = False) -> Result:
    print(f"\n==> {label}: {' '.join(cmd)}", flush=True)
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
    except OSError as exc:
        return Result(label, cmd, 127, time.perf_counter() - started, f"failed to start: {exc}")
    seconds = time.perf_counter() - started
    output = (proc.stdout or "").rstrip()

    # Some toolchains may not have a subcommand yet; treat "unknown"/"not found subcommand"
    # as a soft skip only for optional steps (fmt).
    if allow_missing_cmd and proc.returncode != 0:
        lower = output.lower()
        if any(s in lower for s in ["unknown", "unrecognized", "no such", "not found", "invalid subcommand"]):
            print(output)
            print(f"<== {label}: SKIPPED (command not supported by this toolchain) in {seconds:.1f}s", flush=True)
            return Result(label, cmd, 0, seconds, output, skipped=True)

    if proc.returncode != 0 or verbose:
        if output:
            print(output)
    else:
        # show a few interesting lines on success
        interesting = [
            line for line in output.splitlines()
            if line.lower().startswith(("ok", "pass", "fail", "error", "warning", "test"))
        ]
        for line in interesting[:20]:
            print(line)

    status = "ok" if proc.returncode == 0 else f"FAILED (exit {proc.returncode})"
    print(f"<== {label}: {status} in {seconds:.1f}s", flush=True)
    return Result(label, cmd, proc.returncode, seconds, output, skipped=False)


def default_out(entry: str) -> str:
    name = entry.rsplit(".", 1)[-1].replace("_", "-")
    # keep it simple and cross-platform; build scripts can choose their own path
    return os.path.join("dist", name)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    blood = shutil.which("blood")
    if not blood:
        print("error: `blood` not found in PATH. Install the Blood toolchain first.", file=sys.stderr)
        return 127

    env = build_env()
    results: list[Result] = []

    if args.fmt:
        results.append(run_step("fmt", [blood, "fmt", "--check"], env=env, verbose=args.verbose, allow_missing_cmd=True))
        if results[-1].returncode != 0:
            return summarize(results)

    if not args.no_check:
        results.append(run_step("check", [blood, "check"], env=env, verbose=args.verbose))
        if results[-1].returncode != 0:
            return summarize(results)

    if not args.no_test:
        results.append(run_step("test", [blood, "test"], env=env, verbose=args.verbose))
        if results[-1].returncode != 0:
            return summarize(results)

    if args.build:
        out = args.out or default_out(args.build)
        out_dir = os.path.dirname(out)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        results.append(run_step("build", [blood, "build", args.build, "-o", out], env=env, verbose=args.verbose))

    return summarize(results)


def summarize(results: list[Result]) -> int:
    print("\n" + "=" * 60)
    print("BLOOD QUALITY GATE SUMMARY")
    print("=" * 60)
    failed = [r for r in results if r.returncode != 0]
    for r in results:
        if r.skipped:
            status = "SKIP"
        elif r.returncode == 0:
            status = "PASS"
        else:
            status = "FAIL"
        print(f"{status:>4}  {r.label:<8} {r.seconds:6.1f}s  {' '.join(r.cmd)}")
    print("-" * 60)
    if failed:
        print(f"RESULT: FAIL ({len(failed)}/{len(results)} steps failed)")
        return 1
    print(f"RESULT: PASS ({len(results)} steps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
