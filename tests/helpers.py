#!/usr/bin/env python3
"""Shared test helpers: in-process script loading and a mocked gh.

Mirrors the upstream conftest fixtures: `load_script` runs a hyphenated
script via runpy, `fake_gh` patches subprocess.run with a queue of
CompletedProcess results and records every call (the `gh` fixture).
"""

import runpy
import subprocess
from collections.abc import Generator
from contextlib import contextmanager
from types import SimpleNamespace
from typing import Any
from unittest import mock


def load_script(path: str) -> SimpleNamespace:
    """Load a script as a namespace (hyphens aren't importable)."""
    return SimpleNamespace(**runpy.run_path(path))


@contextmanager
def fake_gh(
    results: list[subprocess.CompletedProcess],
) -> Generator[SimpleNamespace]:
    """Patch subprocess.run with a results queue; yields the call recorder."""
    calls: list[list[str]] = []
    queue = list(results)

    def run(cmd: list, **kwargs: Any) -> subprocess.CompletedProcess:

        cmd = list(cmd)
        calls.append(cmd)
        result = queue.pop(0)
        if kwargs.get("check") and result.returncode:
            raise subprocess.CalledProcessError(
                result.returncode, cmd, result.stdout, result.stderr
            )
        return result

    with mock.patch("subprocess.run", side_effect=run):
        yield SimpleNamespace(calls=calls)
