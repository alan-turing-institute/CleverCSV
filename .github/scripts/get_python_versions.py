#!/usr/bin/env python3
"""Fetch the earliest non-EOL and latest stable Python versions."""

import json
import sys
import urllib.request

from typing import List

RELEASE_CYCLE_URL = "https://peps.python.org/api/release-cycle.json"
ACTIVE_STATUSES = {"bugfix", "security"}
FALLBACK_VERSIONS = ["3.11", "3.15"]


def get_python_versions() -> List[str]:
    try:
        with urllib.request.urlopen(RELEASE_CYCLE_URL, timeout=15) as response:
            data = json.load(response)
        active = [
            version
            for version, info in data.items()
            if info.get("status") in ACTIVE_STATUSES
        ]
        active.sort(key=lambda v: tuple(map(int, v.split("."))))
        versions = [active[0], active[-1]] if len(active) >= 2 else active
        if not versions:
            raise ValueError("No active Python versions found")
        return versions
    except Exception as exc:
        print(
            f"Warning: failed to fetch Python versions ({exc}); "
            f"using fallback {FALLBACK_VERSIONS}",
            file=sys.stderr,
        )
        return FALLBACK_VERSIONS


def main() -> None:
    print(json.dumps(get_python_versions()))


if __name__ == "__main__":
    main()
