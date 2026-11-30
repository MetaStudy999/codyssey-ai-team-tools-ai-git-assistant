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
    number = float(value)
    if not 0 <= number <= 2:
        raise argparse.ArgumentTypeError("temperature는 0~2 범위여야 합니다.")
    return number


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("양의 정수를 입력하세요.")
    return number


def _convention_scope(value: str) -> str:
    if len(value) > 32 or re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value) is None:
        raise argparse.ArgumentTypeError("팀 범위는 1~32자의 소문자 영문·숫자와 내부 하이픈을 사용하세요.")
    return value


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Git 변경사항을 요약하여 초안을 출력합니다.")
    commands = parser.add_subparsers(dest="mode", required=True)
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
    parser = _parser()
    args = parser.parse_args(argv)
    if not args.model.strip():
        parser.error("-model 값을 입력하세요.")
    try:
        changes = collect_changes(Path.cwd())
        if not changes.changes:
            print("변경 사항이 없습니다.")
            return 0
        key = os.environ.get("OPENAI_API_KEY", "").strip() or os.environ.get("AI_API_KEY", "").strip()
        if not key:
            raise APIError("OPENAI_API_KEY 또는 AI_API_KEY 환경변수를 설정하세요.")
        context = prepare_context(changes, safe_mode=args.safe_mode, api_key=key)
        messages = build_messages(args.mode, context, convention_scope=args.convention_scope)
        if context["context_limited"]:
            print("[INFO] 안전 모드의 전송 범위 제한이 적용되었습니다.", file=sys.stderr)
        print(f"[INFO] 변경 파일 {len(changes.changes)}개 · AI API 요청 1회 시도", file=sys.stderr)
        text = generate(messages, api_key=key, model=args.model.strip(),
                        temperature=args.temperature, max_tokens=args.max_tokens)
        text = redact(text, api_key=key) if args.safe_mode else text.replace(key, "[MASKED]")
        draft, warning = format_draft(args.mode, text, convention_scope=args.convention_scope)
        if warning:
            print(f"[WARN] {warning}", file=sys.stderr)
        print(draft)
    except (GitError, APIError, DraftError) as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
