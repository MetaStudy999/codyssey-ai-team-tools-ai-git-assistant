"""Validate model drafts and format them for human review."""

import re
import unicodedata


class DraftError(Exception):
    """The model's output did not meet the draft format."""


# PR 본문에 필요한 섹션 이름과 순서입니다. 입력을 검사할 때와 본문을 다시 만들 때 같은 값을 씁니다.
_SECTIONS = ("Why", "What", "How to Test")


def format_draft(
    mode: str,
    text: str,
    *,
    convention_scope: str | None = None,
) -> tuple[str, str | None]:
    # 반환값은 (출력할 초안, 선택적 경고)입니다. 형식 오류는 DraftError로 알립니다.
    # 윈도우식 줄바꿈(CRLF)을 LF로 바꾸고, 줄바꿈 외의 제어문자나 보이지 않는 형식 문자를 걸러냅니다.
    text = text.replace("\r\n", "\n")
    blocked_categories = {"Cc", "Cf", "Cs", "Zl", "Zp"}
    if any(char != "\n" and unicodedata.category(char) in blocked_categories for char in text):
        raise DraftError("초안에 터미널 제어문자가 포함되어 있습니다.")
    lines = text.strip().split("\n")
    # 응답 전체를 감싼 Markdown 코드 블록은 시작 줄과 끝 줄이 모두 맞을 때만 벗깁니다.
    if len(lines) >= 3 and re.fullmatch(r"```(?:markdown|md|text)?", lines[0], re.I):
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
    # 첫 줄이 제목입니다. 모드별 최대 길이와 Markdown 제목·인용·목록 표식으로 시작하는지 확인합니다.
    title = lines[0].strip()
    limit = 72 if mode == "commit" else 80
    if not title or len(title) > limit or re.match(r"^(?:[#>`]|[-*+]\s)", title):
        raise DraftError(f"초안 제목은 Markdown 표식 없이 1~{limit}자여야 합니다.")
    if convention_scope is not None:
        # re.escape는 범위 이름을 정규식의 특수 기호로 해석하지 않도록 합니다.
        # 접두사 뒤의 설명은 공백이 아닌 글자로 시작해야 합니다.
        prefix_pattern = rf"(?:feat|fix|docs)\({re.escape(convention_scope)}\): \S.*"
        if re.fullmatch(prefix_pattern, title) is None:
            raise DraftError("초안 제목이 지정한 팀 규약을 따르지 않습니다.")

    if mode == "commit":
        # 제목 뒤에 내용이 있으면 오류입니다. 51~72자는 초안을 반환하면서 권장 길이 경고도 돌려줍니다.
        if any(line.strip() for line in lines[1:]):
            raise DraftError("커밋 초안은 제목 한 줄이어야 합니다.")
        warning = "커밋 제목이 권장 길이 50자를 넘었습니다." if len(title) > 50 else None
        return f"--- Commit Message ---\n{title}", warning

    # PR 본문은 섹션마다 불릿 텍스트를 리스트에 모읍니다. groups의 길이로 다음에 올 헤더를 알 수 있습니다.
    groups: list[list[str]] = []
    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        if len(groups) < len(_SECTIONS) and line == f"## {_SECTIONS[len(groups)]}":
            groups.append([])
            continue
        # 현재 섹션에서 -, *, +로 시작하는 불릿을 읽습니다. 기호만 있는 항목은 내용으로 세지 않습니다.
        bullet = re.fullmatch(r"[-*+] +(.+)", line)
        if not groups or not bullet or bullet[1].strip() in {"-", "*", "+"}:
            raise DraftError("PR 본문에는 Why, What, How to Test 헤더와 불릿이 필요합니다.")
        groups[-1].append(bullet[1].strip())
    if len(groups) != len(_SECTIONS) or any(not group for group in groups):
        raise DraftError("PR 본문의 세 섹션에는 각각 불릿이 한 개 이상 필요합니다.")
    # zip으로 섹션 이름과 각 불릿 리스트를 짝지어, 헤더와 '- ' 표식이 일정한 본문을 만듭니다.
    body = "\n\n".join(
        "\n".join([f"## {heading}", *(f"- {bullet}" for bullet in bullets)])
        for heading, bullets in zip(_SECTIONS, groups)
    )
    return f"--- PR Title ---\n{title}\n\n--- PR Body ---\n{body}", None
