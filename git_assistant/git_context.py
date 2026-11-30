"""Read Git changes without modifying the repository."""

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


class GitError(Exception):
    """A Git command or its output could not be read."""


@dataclass(frozen=True)
class Change:
    status: str
    path: str
    original_path: str | None = None


@dataclass(frozen=True)
class GitContext:
    changes: tuple[Change, ...]
    staged_diff: str
    unstaged_diff: str


def _git(path: Path, *arguments: str) -> bytes:
    command = [
        "git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
        *arguments,
    ]
    try:
        result = subprocess.run(
            command, cwd=path, capture_output=True, check=True, timeout=15,
        )
    except FileNotFoundError as error:
        raise GitError("Git 명령 또는 현재 디렉터리를 찾을 수 없습니다.") from error
    except subprocess.TimeoutExpired as error:
        raise GitError(f"Git {arguments[0]} 실행 시간이 초과되었습니다.") from error
    except subprocess.CalledProcessError as error:
        if arguments[0] == "rev-parse":
            raise GitError("Git 작업 트리의 루트를 확인할 수 없습니다.") from error
        raise GitError(f"Git {arguments[0]} 실행에 실패했습니다.") from error
    except OSError as error:
        raise GitError("Git 명령을 실행할 수 없습니다.") from error
    return result.stdout


def _text(raw: bytes) -> str:
    return raw.decode("utf-8", errors="backslashreplace")


def _changes(raw: bytes) -> tuple[Change, ...]:
    if not raw:
        return ()
    entries = iter(raw.removesuffix(b"\0").split(b"\0"))
    changes = []
    for entry in entries:
        status, separator, path = entry[:2], entry[2:3], entry[3:]
        if separator != b" " or not path:
            raise GitError("Git status의 변경 파일 형식을 해석할 수 없습니다.")
        original_path = None
        if b"R" in status or b"C" in status:
            # Porcelain v1 -z emits the new path before the original path.
            original = next(entries, b"")
            if not original:
                raise GitError("Git status에서 이름 변경 전 경로를 찾을 수 없습니다.")
            original_path = _text(original)
        changes.append(Change(_text(status), _text(path), original_path))
    return tuple(changes)


def collect_changes(path: Path) -> GitContext:
    """Discover the worktree root and collect paths and the two tracked diffs."""
    root_bytes = _git(path, "rev-parse", "--show-toplevel")
    root = Path(os.fsdecode(root_bytes.removesuffix(b"\n")))
    changes = _changes(_git(
        root, "status", "--porcelain=v1", "-z", "--untracked-files=all",
        "--renames", "--ignore-submodules=dirty",
    ))
    if not changes or all(change.status == "??" for change in changes):
        return GitContext(changes, "", "")

    options = (
        "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--find-renames",
        "--submodule=short", "--ignore-submodules=dirty", "--ita-invisible-in-index",
    )
    staged = _git(root, *options, "--cached", "--")
    unstaged = _git(root, *options, "--")
    return GitContext(changes, _text(staged), _text(unstaged))
