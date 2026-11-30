"""Validate model drafts and format them for human review."""

import re
import unicodedata


class DraftError(Exception):
    """The model's output did not meet the draft format."""


_SECTIONS = ("Why", "What", "How to Test")


def format_draft(
    mode: str,
    text: str,
    *,
    convention_scope: str | None = None,
) -> tuple[str, str | None]:
    text = text.replace("\r\n", "\n")
    blocked_categories = {"Cc", "Cf", "Cs", "Zl", "Zp"}
    if any(char != "\n" and unicodedata.category(char) in blocked_categories for char in text):
        raise DraftError("초안에 터미널 제어문자가 포함되어 있습니다.")
    lines = text.strip().split("\n")
    if len(lines) >= 3 and re.fullmatch(r"```(?:markdown|md|text)?", lines[0], re.I):
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
    title = lines[0].strip()
    limit = 72 if mode == "commit" else 80
    if not title or len(title) > limit or re.match(r"^(?:[#>`]|[-*+]\s)", title):
        raise DraftError(f"초안 제목은 Markdown 표식 없이 1~{limit}자여야 합니다.")
    if convention_scope is not None:
        prefix_pattern = rf"(?:feat|fix|docs)\({re.escape(convention_scope)}\): \S.*"
        if re.fullmatch(prefix_pattern, title) is None:
            raise DraftError("초안 제목이 지정한 팀 규약을 따르지 않습니다.")

    if mode == "commit":
        if any(line.strip() for line in lines[1:]):
            raise DraftError("커밋 초안은 제목 한 줄이어야 합니다.")
        warning = "커밋 제목이 권장 길이 50자를 넘었습니다." if len(title) > 50 else None
        return f"--- Commit Message ---\n{title}", warning

    groups: list[list[str]] = []
    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        if len(groups) < len(_SECTIONS) and line == f"## {_SECTIONS[len(groups)]}":
            groups.append([])
            continue
        bullet = re.fullmatch(r"[-*+] +(.+)", line)
        if not groups or not bullet or bullet[1].strip() in {"-", "*", "+"}:
            raise DraftError("PR 본문에는 Why, What, How to Test 헤더와 불릿이 필요합니다.")
        groups[-1].append(bullet[1].strip())
    if len(groups) != len(_SECTIONS) or any(not group for group in groups):
        raise DraftError("PR 본문의 세 섹션에는 각각 불릿이 한 개 이상 필요합니다.")
    body = "\n\n".join(
        "\n".join([f"## {heading}", *(f"- {bullet}" for bullet in bullets)])
        for heading, bullets in zip(_SECTIONS, groups)
    )
    return f"--- PR Title ---\n{title}\n\n--- PR Body ---\n{body}", None
