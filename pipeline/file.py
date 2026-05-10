# Stage 4: Git filing — commits and pushes generated outputs to byomes/charlie

import subprocess
import sys
from pathlib import Path

REPO_PATH = Path(r"C:\Users\billy\repos\charlie")


def _git(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    cmd = "git " + subprocess.list2cmdline(args)
    result = subprocess.run(
        cmd,
        cwd=str(REPO_PATH),
        capture_output=True,
        text=True,
        encoding="utf-8",
        shell=True,
    )
    if check and result.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed:\n{result.stderr.strip()}")
    return result


def file_outputs(sermon_date: str, output_files: dict[str, str]) -> None:
    """
    Copy generated output files into the repo, commit, and push.

    Args:
        sermon_date:  YYYY-MM-DD string used as the output subfolder name
        output_files: {content_type: absolute_file_path} — succeeded outputs from generate_all()
    """
    if not REPO_PATH.exists():
        print(f"Error: repo not found at {REPO_PATH}")
        print("Clone it first: git clone https://github.com/byomes/charlie C:\\Users\\billy\\repos\\charlie")
        sys.exit(1)

    if not output_files:
        print("No outputs to file.")
        return

    # Pull latest before writing anything (skip if repo has no commits yet)
    has_commits = _git(["rev-parse", "HEAD"], check=False).returncode == 0
    if has_commits:
        _git(["pull", "--rebase", "origin", "main"])

    # Copy each output file into outputs/<sermon_date>/ in the repo
    dest_dir = REPO_PATH / "outputs" / sermon_date
    dest_dir.mkdir(parents=True, exist_ok=True)

    staged: list[str] = []
    for content_type, src_path in output_files.items():
        src = Path(src_path)
        dest = dest_dir / src.name
        dest.write_bytes(src.read_bytes())
        rel = str(dest.relative_to(REPO_PATH))
        _git(["add", rel])
        staged.append(content_type)
        print(f"  Staged: {rel}")

    content_list = ", ".join(staged)
    commit_msg = f"Charlie: {sermon_date} -- {content_list}"
    _git(["commit", "-m", commit_msg])
    _git(["push", "origin", "main"])

    print(f"\nFiled and pushed: {commit_msg}")
    print(f"Repo: https://github.com/byomes/charlie")
