"""Run gallery snippets and generate images for documentation.

Usage:
    python scripts/build_gallery.py

Each snippet in gallery/snippets/ is run in a temporary directory.
The output files are the gallery images.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SNIPPETS_DIR = Path(__file__).parent.parent / "gallery" / "snippets"
GALLERY_DIR = Path(__file__).parent.parent / "docs" / "gallery"


def main() -> int:
    GALLERY_DIR.mkdir(parents=True, exist_ok=True)

    snippets = sorted(SNIPPETS_DIR.glob("*.py"))
    if not snippets:
        print("No snippets found in gallery/snippets/")
        return 1

    for snippet in snippets:
        name = snippet.stem
        print(f"Running {snippet.name}...")

        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy2(snippet, Path(tmp) / snippet.name)
            result = subprocess.run(
                [sys.executable, snippet.name],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode != 0:
                print(f"  FAILED: {result.stderr}")
                return 1

            for f in Path(tmp).iterdir():
                if f.suffix in {".docx", ".pdf", ".pptx", ".xlsx"}:
                    dest = GALLERY_DIR / f"{name}{f.suffix}"
                    shutil.copy2(f, dest)
                    print(f"  Created {dest}")

    print("Gallery build complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
