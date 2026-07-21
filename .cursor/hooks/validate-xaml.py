# afterFileEdit advisory XAML validation — project SSOT
# stdin: JSON with file_path (+ edits, ...). utf-8-sig tolerant.
# stdout: protocol only — exactly one JSON object `{}` per run.
# Config/validator errors -> stderr + exit 1. Non-xaml -> silent 0.
# No exit 2 / failClosed. No network, no file writes.

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def hook_err(msg: str) -> None:
    print(f"HOOK validate-xaml: {msg}", file=sys.stderr)


def emit_stdout_protocol() -> None:
    sys.stdout.write(json.dumps({}))
    sys.stdout.flush()


def _pipe_text(data: bytes | None) -> str:
    if not data:
        return ""
    return data.decode("utf-8", errors="replace")


def _forward_validator_output(stdout: bytes | None, stderr: bytes | None) -> None:
    out = _pipe_text(stdout)
    err = _pipe_text(stderr)
    if out:
        sys.stderr.write(out)
        if not out.endswith("\n"):
            sys.stderr.write("\n")
    if err:
        sys.stderr.write(err)
        if not err.endswith("\n"):
            sys.stderr.write("\n")
    sys.stderr.flush()


def main() -> int:
    raw = sys.stdin.buffer.read()
    if not raw.strip():
        hook_err("empty stdin; expected afterFileEdit JSON")
        return 1
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except Exception:
        hook_err("invalid stdin JSON")
        return 1

    if not isinstance(payload, dict):
        hook_err("invalid stdin JSON")
        return 1

    path = payload.get("file_path")
    if path is None or not str(path).strip():
        hook_err("missing file_path in stdin JSON")
        return 1

    path_str = str(path).strip()
    if not path_str.lower().endswith(".xaml"):
        return 0

    root = os.environ.get("CURSOR_PROJECT_DIR") or os.getcwd()
    validator = Path(root) / "_validate_xaml.py"
    if not validator.is_file():
        hook_err(f"_validate_xaml.py not found at {validator}")
        return 1

    try:
        proc = subprocess.run(
            [sys.executable, str(validator)],
            cwd=root,
            shell=False,
            timeout=50,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except subprocess.TimeoutExpired as exc:
        _forward_validator_output(exc.stdout, exc.stderr)
        hook_err("validator timed out after 50s")
        return 1
    except OSError as exc:
        hook_err(f"failed to start validator: {exc}")
        return 1

    if proc.returncode == 0:
        return 0

    _forward_validator_output(proc.stdout, proc.stderr)
    hook_err(
        f"validator failed with exit code {proc.returncode} (hook normalizes to 1)"
    )
    return 1


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception as exc:
        hook_err(f"unexpected error: {type(exc).__name__}")
        code = 1
    emit_stdout_protocol()
    sys.exit(code)
