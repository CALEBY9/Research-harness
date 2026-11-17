#!/usr/bin/env python3
"""Compare repository skills with the live host-installed skills.

The repository skills/ tree and the host skills/ tree (e.g. ~/.agents/skills)
drift independently: hosts load the installed copies while development happens
in the repository. This tool reports file-level drift in both directions and
never writes. Run it before syncing either side by hand.

Usage:
  python scripts/sync_check.py                  # compare all shared skills
  python scripts/sync_check.py --skill nature-decision research-agent
  python scripts/sync_check.py --host D:/path/to/skills
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("sync_check")

NOISE_DIRS = {"__pycache__", ".pytest_cache"}


def list_files(root: Path) -> dict[str, Path]:
    """Return relative-path -> absolute-path map, skipping noise directories."""
    files: dict[str, Path] = {}
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if path.is_file() and not (set(rel_parts) & NOISE_DIRS) and ".git" not in rel_parts:
            files[path.relative_to(root).as_posix()] = path
    return files


def compare_skill(repo_skill: Path, host_skill: Path) -> list[str]:
    """Return diff report lines for one skill pair; empty means in sync."""
    repo_files = list_files(repo_skill)
    host_files = list_files(host_skill)
    lines: list[str] = []
    for rel in sorted(set(repo_files) - set(host_files)):
        lines.append(f"    repo-only:        {rel}")
    for rel in sorted(set(host_files) - set(repo_files)):
        lines.append(f"    host-only:        {rel}")
    for rel in sorted(set(repo_files) & set(host_files)):
        if repo_files[rel].read_bytes() != host_files[rel].read_bytes():
            lines.append(f"    differs:          {rel}")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent / "skills")
    parser.add_argument("--host", type=Path, default=Path.home() / ".agents" / "skills")
    parser.add_argument("--skill", nargs="*", help="limit to these skill names")
    args = parser.parse_args()

    if not args.repo.is_dir():
        log.error("repo skills directory not found: %s", args.repo)
        return 2
    if not args.host.is_dir():
        log.error("host skills directory not found: %s", args.host)
        return 2

    repo_skills = {p.name for p in args.repo.iterdir() if p.is_dir() and not p.name.startswith(".")}
    host_skills = {p.name for p in args.host.iterdir() if p.is_dir() and not p.name.startswith(".")}
    shared = sorted((repo_skills & host_skills) if not args.skill else set(args.skill))

    drifted = 0
    for name in shared:
        lines = compare_skill(args.repo / name, args.host / name)
        if lines:
            drifted += 1
            log.info("[DRIFT] %s", name)
            for line in lines:
                log.info(line)
        else:
            log.info("[ok]    %s", name)
    for name in sorted((repo_skills - host_skills) if not args.skill else set()):
        log.info("[repo-only skill] %s (not installed on host)", name)
    for name in sorted((host_skills - repo_skills) if not args.skill else set()):
        log.info("[host-only skill] %s (not tracked in repo)", name)

    log.info("---")
    log.info("shared skills: %d, drifted: %d", len(shared), drifted)
    return 0


if __name__ == "__main__":
    sys.exit(main())
