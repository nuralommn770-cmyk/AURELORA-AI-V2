#!/usr/bin/env python3
"""AURELORA AI — Main Entry Point for Android + Termux (Offline-First)."""

from __future__ import annotations

import os
import sys

# Ensure imports resolve cleanly regardless of current working directory.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.controller import AureloraController
from interface.terminal import run_terminal


def main() -> None:
    controller = AureloraController(base_dir=BASE_DIR)
    run_terminal(controller)


if __name__ == "__main__":
    main()
