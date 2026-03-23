#!/usr/bin/env python3
"""
Bootstrap script for the engramize scaffold.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
VENV_DIR = PROJECT_ROOT / "venv"


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(cmd, text=True, **kwargs)
    if result.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)}")
    return result


def main() -> None:
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or higher is required.")

    print("Setting up engramize...")

    if not VENV_DIR.exists():
        run([sys.executable, "-m", "venv", str(VENV_DIR)])

    is_windows = platform.system() == "Windows"
    bin_dir = "Scripts" if is_windows else "bin"
    python_name = "python.exe" if is_windows else "python"
    pip_name = "pip.exe" if is_windows else "pip"
    python = VENV_DIR / bin_dir / python_name
    pip = VENV_DIR / bin_dir / pip_name

    run([str(pip), "install", "--upgrade", "pip"])
    run([str(pip), "install", "-r", str(PROJECT_ROOT / "requirements.txt")])

    config = {
        "mcpServers": {
            "engramize": {
                "command": str(python),
                "args": [str(PROJECT_ROOT / "server.py")],
            }
        }
    }
    config_path = PROJECT_ROOT / "mcp_config.json"
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

    print(f"Wrote MCP config to {config_path}")
    print(json.dumps(config, indent=2))
    print(f"Run the HTTP app with: {python} {PROJECT_ROOT / 'webui.py'}")
    print(f"Run the MCP server with: {python} {PROJECT_ROOT / 'server.py'}")


if __name__ == "__main__":
    main()
