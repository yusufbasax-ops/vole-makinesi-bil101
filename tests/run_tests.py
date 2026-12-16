"""Run CLI regression cases against fixed stdout fixtures."""
import difflib
import json
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent


def run_program(program, args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / "vole.py"), program, *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
        check=False,
    )


def main():
    cases = json.loads((TESTS / "cases.json").read_text(encoding="utf-8"))
    passed = 0
    for case in cases:
        program = case["program"]
        args = case.get("args", [])
        expected = (TESTS / case["expected"]).read_text(encoding="utf-8")
        try:
            result = run_program(program, args)
            trace_matches = True
            if "traceIncludes" in case:
                traced = run_program(program, [*args, "--trace"])
                trace_matches = (
                    traced.returncode == case["status"]
                    and not traced.stderr
                    and all(marker in traced.stdout for marker in case["traceIncludes"])
                )
        except subprocess.TimeoutExpired:
            print(f"FAIL  {program}: timeout")
            continue

        if result.stdout == expected and result.returncode == case["status"] and not result.stderr and trace_matches:
            print(f"PASS  {program}")
            passed += 1
            continue
        print(f"FAIL  {program} (exit {result.returncode}, expected {case['status']})")
        if result.stderr:
            print(result.stderr, end="")
        if not trace_matches:
            print("Required trace text missing")
        diff = difflib.unified_diff(
            expected.splitlines(keepends=True), result.stdout.splitlines(keepends=True),
            fromfile="expected", tofile="actual",
        )
        print("".join(diff), end="")

    print(f"{passed}/{len(cases)} passed")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())

