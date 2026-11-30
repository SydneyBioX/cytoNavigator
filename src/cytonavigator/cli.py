"""Command-line launcher for the local Chainlit application."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .presets import TEMPLATE_PATH, user_presets_path


def init_models() -> int:
    """Copy the model presets template to the user's presets file."""
    target = user_presets_path()
    if target.exists():
        print(f"{target} already exists; edit it or remove it first.")
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE_PATH, target)
    print(f"Wrote {target}")
    return 0


def main() -> int:
    if sys.argv[1:] == ["init-models"]:
        return init_models()
    app = Path(__file__).parents[2] / "app.py"
    environment = dict(os.environ)
    # Some clusters export DEBUG=release for unrelated software; Chainlit parses
    # DEBUG as a boolean before it imports the application.
    environment["DEBUG"] = "false"
    return subprocess.call(
        [sys.executable, "-m", "chainlit", "run", str(app)], env=environment
    )
