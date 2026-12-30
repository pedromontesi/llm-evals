"""Collects what identifies a run."""

import hashlib
import subprocess
from collections.abc import Mapping
from pathlib import Path


def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def fingerprints(files: Mapping[str, Path]) -> dict[str, str]:
    return {name: fingerprint(path) for name, path in files.items()}


def git_commit() -> str | None:
    """Short commit hash, with a '-dirty' suffix when there are uncommitted changes."""
    try:
        result = subprocess.run(
            ["git", "describe", "--always", "--dirty"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None
