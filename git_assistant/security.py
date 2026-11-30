"""Apply the outgoing Git context policy and redact recognized sensitive values."""

import re

from .git_context import GitContext

# 안전 모드에서는 파일 목록과 diff에 각각 한도를 적용합니다. 문자의 개수와 줄의 개수는 따로 셉니다.
MAX_PATH_ROWS = 10
MAX_PATH_CHARS = 512
MAX_DIFF_SECTIONS = 10
MAX_DIFF_LINES = 200
MAX_LINE_CHARS = 512
MAX_DIFF_CHARS = 32_768

_MASK = "[REDACTED]"
# Git이 파일별 변경 구간을 시작할 때 붙이는 헤더입니다. 일반 diff와 병합 diff의 표기를 함께 인식합니다.
_DIFF_HEADERS = ("diff --git ", "diff --cc ", "diff --combined ")
# splitlines가 인식하는 줄 끝 문자들입니다. 긴 줄이 잘릴 때에도 줄 경계를 유지하는 데 사용합니다.
_LINE_BREAKS = "\r\n\v\f\x1c\x1d\x1e\x85\u2028\u2029"
# PEM으로 된 비공개 키는 시작과 끝 표식 사이에 여러 줄을 담을 수 있습니다.
# 시작부터 끝 표식까지 한꺼번에 가립니다. 끝 표식이 빠진 경우에는 문자열 끝까지 가립니다.
_PEM = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
    r"[\s\S]*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----|\Z)"
)
# 괄호로 보관한 Bearer 표식이나 설정 이름은 남기고, 그 뒤의 값만 마스킹하는 데 사용합니다.
_BEARER = re.compile(r"(?i)(\bbearer[ \t]+)[a-z0-9._~+/-]+=*")
_ASSIGNMENT = re.compile(
    r"(?i)(?<![\w-])([\"']?(?:[\w-]*[_-])?"
    r"(?:api[_-]?key|access[_-]?key|token|password|passwd|pwd|secret|private[_-]?key)"
    r"[\"']?[ \t]*[:=][ \t]*)"
    r"(?:\[REDACTED\]|\"(?:[^\"\\\r\n]|\\[^\r\n])*\"?"
    r"|'(?:[^'\\\r\n]|\\[^\r\n])*'?|[^\s,;#\]}\"']+)"
)
# 알려진 서비스의 토큰은 접두사와 문자 형식으로 찾습니다. 이메일도 별도 패턴으로 찾아 가립니다.
_PROVIDER_TOKEN = re.compile(
    r"sk-(?:proj-|svcacct-)?[a-zA-Z0-9_-]{16,}"
    r"|gh[pousr]_[a-zA-Z0-9_]{16,}|github_pat_[a-zA-Z0-9_]{16,}"
    r"|(?:AKIA|ASIA)[A-Z0-9]{16}|xox[baprs]-[a-zA-Z0-9-]{16,}"
    r"|AIza[a-zA-Z0-9_-]{35}"
)
_EMAIL = re.compile(
    r"(?i)(?<![a-z0-9._%+'-])[a-z0-9._%+'-]+"
    r"@[a-z0-9.-]+\.[a-z]{2,63}(?![a-z0-9-]|\.[a-z0-9])"
)


def _redact_active_key(text: str, *, api_key: str) -> str:
    # 현재 요청에 쓰는 키는 형식에 상관없이 값이 같은 부분을 가립니다. 빈 키라면 텍스트를 그대로 돌려줍니다.
    key = api_key.strip()
    return text.replace(key, _MASK) if key else text


def redact(text: str, *, api_key: str) -> str:
    """Mask the active key and common credential and email patterns."""
    # 정규식의 sub는 일치하는 내용을 바꿉니다. \g<1>은 첫 번째 괄호에 잡힌 원문을 그대로 사용한다는 뜻입니다.
    text = _redact_active_key(text, api_key=api_key)
    text = _PEM.sub(_MASK, text)
    text = _BEARER.sub(r"\g<1>" + _MASK, text)
    text = _ASSIGNMENT.sub(r"\g<1>" + _MASK, text)
    text = _PROVIDER_TOKEN.sub(_MASK, text)
    return _EMAIL.sub(_MASK, text)


def _limit_diffs(staged: str, unstaged: str) -> tuple[str, str, bool]:
    """Share one budget, consuming the staged patch before the unstaged patch."""
    # 스테이징된 diff부터 읽습니다. 카운터를 바깥에 두어 두 diff가 구간 수, 줄 수, 글자 수 한도를 공유합니다.
    excerpts = []
    sections = line_count = char_count = 0
    limited = False
    for patch in (staged, unstaged):
        lines = []
        # keepends=True는 각 줄에 줄바꿈을 남깁니다. 그래야 발췌를 이어 붙일 때 원래 줄 구분을 살릴 수 있습니다.
        for line in patch.splitlines(keepends=True):
            if line.startswith(_DIFF_HEADERS):
                sections += 1
            # 한 줄에 쓸 수 있는 글자 수는 줄당 한도와 전체에서 남은 글자 수 중 작은 값입니다.
            room = min(MAX_LINE_CHARS, MAX_DIFF_CHARS - char_count)
            if sections > MAX_DIFF_SECTIONS or line_count >= MAX_DIFF_LINES or room <= 0:
                limited = True
                break
            if len(line) > room:
                # 잘릴 줄에 줄바꿈이 있었다면 마지막 한 자리를 LF에 남겨, 다음 줄과 붙지 않게 합니다.
                ending = "\n" if line[-1] in _LINE_BREAKS else ""
                line = line[:room - len(ending)] + ending
                limited = True
            lines.append(line)
            line_count += 1
            char_count += len(line)
        # 빈 diff도 같은 순서로 빈 문자열을 담습니다. 마지막에는 두 발췌문과 생략 여부를 반환합니다.
        excerpts.append("".join(lines))
    return excerpts[0], excerpts[1], limited


def prepare_context(
    changes: GitContext,
    *,
    safe_mode: bool,
    api_key: str,
) -> dict[str, object]:
    """Turn collected Git data into the prompt's bounded context when requested."""
    # 두 모드 모두 현재 키를 가립니다. 안전 모드에서는 알려진 민감정보 패턴도 가리고 파일 목록 길이를 제한합니다.
    clean = redact if safe_mode else _redact_active_key
    selected = changes.changes[:MAX_PATH_ROWS] if safe_mode else changes.changes
    limited = len(selected) < len(changes.changes)
    paths = []
    for change in selected:
        row = {"status": change.status}
        # getattr는 이름으로 객체의 필드를 읽습니다. 현재 경로와 이전 경로가 있으면 같은 방식으로 처리합니다.
        for field in ("path", "original_path"):
            path = getattr(change, field)
            if path is None:
                continue
            path = clean(path, api_key=api_key)
            if safe_mode and len(path) > MAX_PATH_CHARS:
                path = path[:MAX_PATH_CHARS]
                limited = True
            row[field] = path
        paths.append(row)

    # 원문에 마스킹을 먼저 적용한 뒤 자릅니다. 그래야 잘리기 전의 전체 패턴을 검사할 수 있습니다.
    staged = clean(changes.staged_diff, api_key=api_key)
    unstaged = clean(changes.unstaged_diff, api_key=api_key)
    if safe_mode:
        staged, unstaged, diff_limited = _limit_diffs(staged, unstaged)
        limited = limited or diff_limited
    # 호출자는 context_limited를 보고 파일 목록, 경로 또는 diff가 잘리거나 생략됐는지 알 수 있습니다.
    return {
        "changes": paths,
        "staged_diff": staged,
        "unstaged_diff": unstaged,
        "context_limited": limited,
    }
