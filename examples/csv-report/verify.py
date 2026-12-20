"""Black-box acceptance example. Does not import the application."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


# An explicit, precomputed oracle; no shared business calculation.
SAMPLE = "name,quantity\napple,2\npear,3\napple,5\n零,0\n梨,4\n"
EXPECTED = {"apple": 7, "pear": 3, "零": 0, "梨": 4}


def file_version(path):
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def execute(app, source, output, cwd):
    command = [sys.executable, str(app), str(source), str(output)]
    started = datetime.now(timezone.utc).isoformat()
    try:
        process = subprocess.run(
            command, cwd=cwd, capture_output=True, timeout=10,
        )
        return {
            "command": command, "cwd": str(cwd), "started_utc": started,
            "returncode": process.returncode,
            "stdout": process.stdout.decode("utf-8", errors="replace"),
            "stderr": process.stderr.decode("utf-8", errors="replace"),
        }
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"command": command, "cwd": str(cwd), "started_utc": started,
                "blocked": str(error)}


def accepts(result, output, expected):
    if result.get("returncode") != 0 or not output.is_file():
        return False
    try:
        actual = json.loads(output.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    # Reject e.g. booleans and floats, which Python may compare equal to ints.
    return (type(actual) is dict and actual == expected
            and all(type(value) is int for value in actual.values()))


def check(app, root, identifier, csv_text, expected=None, preserve=False):
    case = root / identifier
    case.mkdir()
    source, output = case / "input.csv", case / "output.json"
    source.write_text(csv_text, encoding="utf-8")
    original = b'{"existing": 42}\n'
    if preserve:
        output.write_bytes(original)
    result = execute(app, source, output, case)
    if "blocked" in result:
        status = "BLOCKED"
    elif expected is not None:
        status = "PASS" if accepts(result, output, expected) else "FAIL"
    else:
        unchanged = output.read_bytes() == original if output.is_file() else False
        untouched = unchanged if preserve else not output.exists()
        rejected = result["returncode"] != 0 and bool(result["stderr"].strip())
        status = "PASS" if rejected and untouched else "FAIL"
    return {
        "id": identifier, "requirement": "R1" if expected is not None else "R2",
        "constraint": ("C2" if identifier == "V2" else "C1")
        if expected is not None else "C3",
        "status": status, "input": str(source), "output": str(output),
        "observed": {
            "output_exists": output.exists(),
            "output_text": output.read_bytes().decode("utf-8", errors="replace")
            if output.is_file() else None,
            "original_output_unchanged": unchanged
            if expected is None and preserve and "blocked" not in result else None,
        },
        "expected": expected if expected is not None else {
            "returncode": "nonzero", "stderr": "nonempty",
            "output": "unchanged" if preserve else "absent",
        },
        "process": result,
    }


def main():
    parser = argparse.ArgumentParser(description="Verify the CSV example independently.")
    parser.add_argument("--app", type=Path, default=Path(__file__).with_name("report.py"))
    parser.add_argument("--evidence-dir", type=Path, default=Path("artifacts/acv"))
    args = parser.parse_args()
    app = args.app.resolve()
    args.evidence_dir.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="run-", dir=args.evidence_dir.resolve()))
    evidence = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "invocation": [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]],
        "cwd": str(Path.cwd()), "version_method": "file checksums; no Git required",
        "verifier": file_version(Path(__file__).resolve()), "checks": [],
    }
    if not app.is_file():
        evidence.update(status="BLOCKED", reason=f"application not found: {app}")
    else:
        evidence["application"] = file_version(app)
        cases = [
            ("V1", SAMPLE, EXPECTED, False),
            ("V2", "name,quantity\n", {}, False),
            ("V3", "name,quantity\napple,2\npear,-1\n", None, False),
            ("V4", "name,quantity\napple,2\npear,1.5\n", None, True),
            ("V5", "name,count\napple,2\n", None, False),
            ("V6", "name,quantity\n ,2\n", None, False),
            ("V7", "name,quantity\napple\n", None, False),
            ("V8", "name,quantity\napple,2,extra\n", None, False),
        ]
        evidence["checks"] = [check(app, root, *case) for case in cases]
        # A real negative control: valid JSON + successful exit, wrong totals.
        fake = root / "wrong_app.py"
        fake.write_text(
            "import pathlib, sys\n"
            "pathlib.Path(sys.argv[2]).write_text('{\"apple\": 5}', encoding='utf-8')\n",
            encoding="utf-8",
        )
        control = check(fake, root, "V9", SAMPLE, EXPECTED)
        control["expected"] = "the V1 acceptance rule must reject the wrong result"
        control["acceptance_rule_rejected"] = control["status"] == "FAIL"
        # A broken fixture (e.g. syntax error) must not count as a good control.
        if control["status"] != "BLOCKED":
            correctly_injected = (control["process"]["returncode"] == 0
                                  and control["observed"]["output_text"] == '{"apple": 5}')
            control["status"] = "PASS" if (
                correctly_injected and control["acceptance_rule_rejected"]
            ) else "FAIL"
        evidence["checks"].append(control)
        statuses = {item["status"] for item in evidence["checks"]}
        evidence["status"] = ("FAIL" if "FAIL" in statuses else
                              "BLOCKED" if "BLOCKED" in statuses else "PASS")
        if file_version(app) != evidence["application"]:
            evidence.update(status="BLOCKED", reason="application changed during verification")
    evidence["finished_utc"] = datetime.now(timezone.utc).isoformat()
    destination = root / "evidence.json"
    destination.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(f"{evidence['status']}: {destination}")
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[evidence["status"]]


if __name__ == "__main__":
    sys.exit(main())
