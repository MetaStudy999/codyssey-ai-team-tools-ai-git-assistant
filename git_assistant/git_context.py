"""Read Git changes without modifying the repository."""

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


class GitError(Exception):
    """A Git command or its output could not be read."""


# dataclass가 필드를 받아 객체를 만드는 코드를 생성합니다. frozen=True는 만든 뒤 필드 재할당을 막습니다.
@dataclass(frozen=True)
class Change:
    # 일반 변경에서 첫 글자는 스테이징 영역, 둘째 글자는 작업 트리의 상태입니다.
    # 예를 들어 " M"은 현재 파일만 수정됐고 그 변경을 다음 커밋에 넣도록 아직 준비하지 않았다는 뜻입니다.
    status: str
    path: str
    # 이름 변경이나 복사 기록에 이전 경로가 들어갑니다. 해당 경로가 없으면 기본값 None을 사용합니다.
    original_path: str | None = None


@dataclass(frozen=True)
class GitContext:
    # 경로 목록과 두 종류의 diff를 한 객체로 묶습니다. diff는 변경 전후를 보여 주는 텍스트입니다.
    # 스테이징 영역에는 다음 커밋에 넣을 변경을 준비하고, 작업 트리에는 현재 편집할 수 있는 파일이 있습니다.
    changes: tuple[Change, ...]
    staged_diff: str
    unstaged_diff: str


def _git(path: Path, *arguments: str) -> bytes:
    # 명령과 각 인자를 목록으로 전달하므로 셸을 거치지 않습니다. *arguments는 받은 인자들을 목록에 펼칩니다.
    # 결과를 페이지 단위로 보여 주는 페이저를 끕니다. 선택적인 잠금과 파일 변경 감시도 꺼 조회 중 부수 동작을 줄입니다.
    command = [
        "git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
        *arguments,
    ]
    try:
        # cwd는 Git을 실행할 디렉터리입니다. 출력을 화면에 내보내지 않고 받아 두며 실패나 시간 초과는 예외로 처리합니다.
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
    # 아직 문자열로 변환하지 않습니다. 경로 목록을 나누는 데 필요한 원본 바이트를 호출자에게 전달합니다.
    return result.stdout


def _text(raw: bytes) -> str:
    # UTF-8로 읽을 수 없는 바이트는 이스케이프 표기로 남겨, 파일 이름이나 diff를 읽는 도중에 실패하지 않게 합니다.
    return raw.decode("utf-8", errors="backslashreplace")


def _changes(raw: bytes) -> tuple[Change, ...]:
    if not raw:
        return ()
    # Git의 -z 옵션은 레코드를 NUL(값이 0인 바이트)로 구분합니다. 경로에 공백이나 줄바꿈이 들어가도 구분할 수 있습니다.
    # 마지막 구분자를 제거하고 반복자를 만듭니다. for와 next는 같은 반복자에서 항목을 하나씩 소비합니다.
    entries = iter(raw.removesuffix(b"\0").split(b"\0"))
    changes = []
    for entry in entries:
        # 각 상태 레코드는 상태 두 바이트, 공백 한 바이트, 경로 순서입니다.
        status, separator, path = entry[:2], entry[2:3], entry[3:]
        if separator != b" " or not path:
            raise GitError("Git status의 변경 파일 형식을 해석할 수 없습니다.")
        original_path = None
        if b"R" in status or b"C" in status:
            # 이름 변경(R)과 복사(C) 레코드는 새 경로 다음에 원래 경로를 둡니다.
            # next로 원래 경로까지 읽어야 다음 반복에서 올바른 상태 레코드를 처리할 수 있습니다.
            original = next(entries, b"")
            if not original:
                raise GitError("Git status에서 이름 변경 전 경로를 찾을 수 없습니다.")
            original_path = _text(original)
        changes.append(Change(_text(status), _text(path), original_path))
    return tuple(changes)


def collect_changes(path: Path) -> GitContext:
    """Discover the worktree root and collect paths and the two tracked diffs."""
    # 하위 폴더에서 실행해도 저장소 전체를 살펴보도록 작업 트리의 루트를 먼저 찾습니다.
    # Git이 출력 끝에 붙인 줄바꿈 하나를 떼고 운영체제의 파일 이름 인코딩으로 읽습니다.
    root_bytes = _git(path, "rev-parse", "--show-toplevel")
    root = Path(os.fsdecode(root_bytes.removesuffix(b"\n")))
    changes = _changes(_git(
        root, "status", "--porcelain=v1", "-z", "--untracked-files=all",
        "--renames", "--ignore-submodules=dirty",
    ))
    # "??"는 Git이 아직 추적하지 않는 파일입니다. 이런 파일만 있으면 이름을 담고 추적 파일의 diff는 생략합니다.
    if not changes or all(change.status == "??" for change in changes):
        return GitContext(changes, "", "")

    # 컬러 코드와 외부 diff 프로그램 및 텍스트 변환을 끄고 Git의 자체 diff를 읽습니다.
    options = (
        "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--find-renames",
        "--submodule=short", "--ignore-submodules=dirty", "--ita-invisible-in-index",
    )
    # --cached는 마지막 커밋과 스테이징 영역을 비교합니다. 첫 커밋 전에는 스테이징한 내용 전체를 보여 줍니다.
    # 기본 diff는 스테이징 영역과 작업 트리를 비교해 아직 스테이징하지 않은 변경을 보여 줍니다.
    # 끝의 -- 뒤에 경로를 주지 않아 두 명령 모두 전체 경로를 대상으로 실행합니다.
    staged = _git(root, *options, "--cached", "--")
    unstaged = _git(root, *options, "--")
    return GitContext(changes, _text(staged), _text(unstaged))
