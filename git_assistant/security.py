"""Apply the outgoing Git context policy and redact recognized sensitive values."""

import re

from .git_context import GitContext

MAX_PATH_ROWS = 10
MAX_PATH_CHARS = 512
MAX_DIFF_SECTIONS = 10
MAX_DIFF_LINES = 200
MAX_LINE_CHARS = 512
MAX_DIFF_CHARS = 32_768

_MASK = "[REDACTED]"
_DIFF_HEADERS = ("diff --git ", "diff --cc ", "diff --combined ")
_LINE_BREAKS = "\r\n\v\f\x1c\x1d\x1e\x85\u2028\u2029"
_PEM = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
    r"[\s\S]*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----|\Z)"
)
_BEARER = re.compile(r"(?i)(\bbearer[ \t]+)[a-z0-9._~+/-]+=*")
_ASSIGNMENT = re.compile(
    r"(?i)(?<![\w-])([\"']?(?:[\w-]*[_-])?"
    r"(?:api[_-]?key|access[_-]?key|token|password|passwd|pwd|secret|private[_-]?key)"
    r"[\"']?[ \t]*[:=][ \t]*)"
    r"(?:\[REDACTED\]|\"(?:[^\"\\\r\n]|\\[^\r\n])*\"?"
    r"|'(?:[^'\\\r\n]|\\[^\r\n])*'?|[^\s,;#\]}\"']+)"
)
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
    key = api_key.strip()
    return text.replace(key, _MASK) if key else text


def redact(text: str, *, api_key: str) -> str:
    """Mask the active key and common credential and email patterns."""
    text = _redact_active_key(text, api_key=api_key)
    text = _PEM.sub(_MASK, text)
    text = _BEARER.sub(r"\g<1>" + _MASK, text)
    text = _ASSIGNMENT.sub(r"\g<1>" + _MASK, text)
    text = _PROVIDER_TOKEN.sub(_MASK, text)
    return _EMAIL.sub(_MASK, text)


def _limit_diffs(staged: str, unstaged: str) -> tuple[str, str, bool]:
    """Share one budget, consuming the staged patch before the unstaged patch."""
    excerpts = []
    sections = line_count = char_count = 0
    limited = False
    for patch in (staged, unstaged):
        lines = []
        for line in patch.splitlines(keepends=True):
            if line.startswith(_DIFF_HEADERS):
                sections += 1
            room = min(MAX_LINE_CHARS, MAX_DIFF_CHARS - char_count)
            if sections > MAX_DIFF_SECTIONS or line_count >= MAX_DIFF_LINES or room <= 0:
                limited = True
                break
            if len(line) > room:
                ending = "\n" if line[-1] in _LINE_BREAKS else ""
                line = line[:room - len(ending)] + ending
                limited = True
            lines.append(line)
            line_count += 1
            char_count += len(line)
        excerpts.append("".join(lines))
    return excerpts[0], excerpts[1], limited


def prepare_context(
    changes: GitContext,
    *,
    safe_mode: bool,
    api_key: str,
) -> dict[str, object]:
    """Turn collected Git data into the prompt's bounded context when requested."""
    clean = redact if safe_mode else _redact_active_key
    selected = changes.changes[:MAX_PATH_ROWS] if safe_mode else changes.changes
    limited = len(selected) < len(changes.changes)
    paths = []
    for change in selected:
        row = {"status": change.status}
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

    staged = clean(changes.staged_diff, api_key=api_key)
    unstaged = clean(changes.unstaged_diff, api_key=api_key)
    if safe_mode:
        staged, unstaged, diff_limited = _limit_diffs(staged, unstaged)
        limited = limited or diff_limited
    return {
        "changes": paths,
        "staged_diff": staged,
        "unstaged_diff": unstaged,
        "context_limited": limited,
    }
