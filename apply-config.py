#!/usr/bin/env python3
"""Wrapper: uruchamia pakiet z src/ bez instalacji (to samo co `poetry run aula-f75-polish-config`)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from aula_f75_polish_config.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
