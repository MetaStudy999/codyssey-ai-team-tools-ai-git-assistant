"""Command-line entry point for B3-2 AI Git Assistant."""

import argparse
import os
from pathlib import Path
import re
import sys

from git_assistant.api import APIError, DEFAULT_MODEL, generate
from git_assistant.git_context import GitError, collect_changes
from git_assistant.output import DraftError, format_draft
from git_assistant.prompts import build_messages
from git_assistant.security import prepare_context, redact


def _temperature(value: str) -> float:
    # 명령줄 옵션은 문자열로 들어옵니다. 먼저 실수로 변환한 뒤 양 끝값을 포함해 0~2인지 확인합니다.
    # 범위를 벗어나면 argparse가 잘못된 옵션을 사용자에게 알려 줍니다.
    number = float(value)
    if not 0 <= number <= 2:
        raise argparse.ArgumentTypeError("temperature는 0~2 범위여야 합니다.")
    return number
#test@naver.com


def _positive(value: str) -> int:
    # 출력 토큰 한도는 1 이상이어야 합니다. 먼저 정수로 변환해 소수나 문자가 섞인 입력을 걸러냅니다.
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("양의 정수를 입력하세요.")
    return number


def _convention_scope(value: str) -> str:
    # 범위는 팀 제목의 괄호 안에 들어갈 이름입니다. fullmatch는 문자열 전체가 규칙에 맞는지 검사합니다.
    # 소문자와 숫자로 이루어진 덩어리를 하이픈 하나로 연결할 수 있으므로 b3-2는 허용됩니다.
    if len(value) > 32 or re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value) is None:
        raise argparse.ArgumentTypeError("팀 범위는 1~32자의 소문자 영문·숫자와 내부 하이픈을 사용하세요.")
    return value


def _parser() -> argparse.ArgumentParser:
    # 하위 명령 중 하나를 반드시 골라야 하며, 고른 이름은 이후 args.mode로 읽습니다.
    parser = argparse.ArgumentParser(description="Git 변경사항을 요약하여 초안을 출력합니다.")
    commands = parser.add_subparsers(dest="mode", required=True)
    # 두 명령에 같은 옵션을 등록합니다. type 함수는 옵션 값을 변환하고 store_true는 플래그가 있을 때 True를 저장합니다.
    for mode, help_text in (("commit", "커밋 메시지"), ("pr", "PR 제목 및 본문")):
        command = commands.add_parser(mode, help=help_text)
        command.add_argument("-model", default=DEFAULT_MODEL, help=f"AI 모델 (기본: {DEFAULT_MODEL})")
        command.add_argument("-temperature", type=_temperature, default=0.3, help="0~2 (기본: 0.3)")
        command.add_argument("-max-tokens", type=_positive, default=300, help="출력 토큰 한도 (기본: 300)")
        command.add_argument("-safe-mode", action="store_true", help="민감정보 마스킹 및 컨텍스트 제한")
        command.add_argument(
            "--convention-scope",
            type=_convention_scope,
            help="팀 제목 규약을 적용할 범위 (예: b3-2)",
        )
    return parser


def main(argv: list[str] | None = None) -> int:
    # 직접 실행할 때 argv가 None이면 argparse가 실제 명령줄을 읽습니다.
    # 테스트는 인자 목록을 직접 넘길 수 있습니다. 잘못된 인자는 argparse가 종료 코드 2로 처리합니다.
    parser = _parser()
    args = parser.parse_args(argv)
    if not args.model.strip():
        parser.error("-model 값을 입력하세요.")
    try:
        # 현재 디렉터리에서 Git 변경을 찾습니다. 초안에 쓸 변경이 없으면 API 키를 읽기 전에 정상 종료합니다.
        changes = collect_changes(Path.cwd())
        if not changes.changes:
            print("변경 사항이 없습니다.")
            return 0
        # 환경변수는 프로그램 밖에서 넘겨받는 설정입니다. OPENAI_API_KEY를 먼저 읽고, 비어 있으면 AI_API_KEY를 확인합니다.
        key = os.environ.get("OPENAI_API_KEY", "").strip() or os.environ.get("AI_API_KEY", "").strip()
        if not key:
            raise APIError("OPENAI_API_KEY 또는 AI_API_KEY 환경변수를 설정하세요.")
        # 저장소 데이터를 마스킹하고 안전 모드의 한도를 적용한 뒤, 요청에 넣을 메시지를 조립합니다.
        context = prepare_context(changes, safe_mode=args.safe_mode, api_key=key)
        messages = build_messages(args.mode, context, convention_scope=args.convention_scope)
        # 진행 정보와 경고는 표준 오류(stderr)로 보냅니다. 생성에 성공하면 표준 출력(stdout)에서 초안만 읽을 수 있습니다.
        if context["context_limited"]:
            print("[INFO] 안전 모드의 전송 범위 제한이 적용되었습니다.", file=sys.stderr)
        print(f"[INFO] 변경 파일 {len(changes.changes)}개 · AI API 요청 1회 시도", file=sys.stderr)
        text = generate(messages, api_key=key, model=args.model.strip(),
                        temperature=args.temperature, max_tokens=args.max_tokens)
        # 응답에서도 현재 키를 가립니다. 안전 모드에서는 인식 가능한 다른 민감정보도 가린 뒤 초안 형식을 검사합니다.
        text = redact(text, api_key=key) if args.safe_mode else text.replace(key, "[MASKED]")
        draft, warning = format_draft(args.mode, text, convention_scope=args.convention_scope)
        if warning:
            print(f"[WARN] {warning}", file=sys.stderr)
        print(draft)
    except (GitError, APIError, DraftError) as error:
        # Git 수집, API 호출, 초안 검증에서 발생한 예상 오류를 같은 형식으로 알리고 종료 코드 1을 반환합니다.
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1
    return 0


# python main.py로 직접 실행할 때만 main을 호출합니다. SystemExit이 반환값을 프로세스 종료 코드로 전달합니다.
if __name__ == "__main__":
    raise SystemExit(main())
