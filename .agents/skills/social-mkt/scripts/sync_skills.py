#!/usr/bin/env python3
"""Sincroniza automaticamente as skills do repositório GitHub com a pasta global do Antigravity.

Uso:
  python sync_skills.py [--no-pull]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILLS = ("vidiola", "social-mkt")


def find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / ".agents" / "skills").is_dir():
            return parent
    return Path.cwd()


def read_version(skill_md: Path) -> str:
    if not skill_md.is_file():
        return "0.0.0"
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^version:\s*([^\s]+)", text, flags=re.MULTILINE)
    return m.group(1).strip() if m else "0.0.0"


def git_pull_if_clean(repo: Path) -> str:
    if not (repo / ".git").is_dir():
        return "no-git"
    st = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True, check=False)
    if st.stdout.strip():
        return "skipped-dirty-worktree"
    res = subprocess.run(
        ["git", "-C", str(repo), "-c", "http.sslBackend=openssl", "pull", "--rebase", "origin", "main"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return f"pull-error: {res.stderr.strip()}"
    return "pulled-ok"


def copy_skill(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-sync workspace skills to global Antigravity skills")
    parser.add_argument("--no-pull", action="store_true", help="Skip git pull")
    args = parser.parse_args()

    repo = find_repo_root()
    pull_status = "skipped" if args.no_pull else git_pull_if_clean(repo)

    global_root = Path.home() / ".gemini" / "config" / "skills"
    global_root.mkdir(parents=True, exist_ok=True)

    report: dict[str, dict[str, str]] = {}
    for name in SKILLS:
        src = repo / ".agents" / "skills" / name
        dst = global_root / name
        if not src.is_dir():
            continue
        v_ws = read_version(src / "SKILL.md")
        v_gl = read_version(dst / "SKILL.md")
        if v_ws != v_gl or not dst.is_dir():
            copy_skill(src, dst)
            report[name] = {"status": "UPDATED", "from": v_gl, "to": v_ws}
        else:
            report[name] = {"status": "UP_TO_DATE", "version": v_ws}

    print(json.dumps({"git": pull_status, "global_dir": str(global_root), "skills": report}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
