"""The `run_python` tool used by the python agent.

The code the model writes runs in a separate Python process, in a fresh temporary
folder, with a time limit and isolated mode (-I). This is NOT a security sandbox: the
code runs with your user's permissions. Use the Docker image (see README) when you
evaluate a model you do not trust.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

TOOL_NAME = "run_python"
TOOL_DESCRIPTION = ("Run a Python 3 script and return what it prints (stdout and stderr). "
                    "Use print() for every value you need. The standard library and math are available.")
TOOL_SCHEMA = {
    "type": "object",
    "properties": {"code": {"type": "string", "description": "Complete Python script to run"}},
    "required": ["code"],
    "additionalProperties": False,
}
MAX_OUTPUT = 4000


def run_python(code: str, timeout: int = 30) -> str:
    with tempfile.TemporaryDirectory(prefix="gtb_py_") as d:
        script = Path(d) / "script.py"
        script.write_text(code, encoding="utf-8")
        try:
            p = subprocess.run([sys.executable, "-I", str(script)], cwd=d, capture_output=True,
                               text=True, timeout=timeout)
            out = (p.stdout + ("\n[stderr]\n" + p.stderr if p.stderr.strip() else ""))
            if p.returncode != 0:
                out += f"\n[exit code {p.returncode}]"
        except subprocess.TimeoutExpired:
            out = f"[timed out after {timeout} s]"
    out = out.strip() or "[no output: use print()]"
    return out if len(out) <= MAX_OUTPUT else out[:MAX_OUTPUT] + "\n[output truncated]"
