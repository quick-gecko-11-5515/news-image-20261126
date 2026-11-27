#!/usr/bin/env python3
"""Standard-library entrypoint that publishes entry.png to MAKEFUN_OUTPUT_DIR."""

from __future__ import annotations

import os
from pathlib import Path
import shutil


def main() -> None:
    repo_root = Path(__file__).resolve().parent
    source_image = repo_root / "entry.png"
    if not source_image.is_file():
        raise FileNotFoundError(f"Expected rendered image at {source_image}")

    output_dir_env = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir_env:
        destination = Path(output_dir_env) / "entry.png"
    else:
        destination = Path("/output/entry.png")

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_image, destination)


if __name__ == "__main__":
    main()
