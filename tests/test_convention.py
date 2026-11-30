"""Check the optional team convention against controlled draft responses."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from main import main


# 팀 규약을 적용하기 전의 제목과 유효한 PR 본문입니다. 여러 시험에서 같은 값을 사용합니다.
_TITLE = "상태 안내 문구 갱신"
_BODY = "\n\n## Why\n- 안내를 명확히 하기 위해\n\n## What\n- 상태 문구 수정\n\n## How to Test\n- 새 문구 확인"


class ConventionTests(unittest.TestCase):
    def setUp(self):
        # 테스트마다 임시 Git 저장소를 준비하고 끝나면 삭제합니다.
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        # 실제 환경의 Git 설정과 인증 정보에 의존하지 않도록 테스트용 환경과 키를 사용합니다.
        environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        environment["OPENAI_API_KEY"] = "synthetic-b02-authentication-fixture"
        environment_patch = patch.dict(os.environ, environment, clear=True)
        environment_patch.start()
        self.addCleanup(environment_patch.stop)
        # 첫 문구를 스테이징한 뒤 파일을 다시 수정합니다. 이 차이가 앱에서 읽는 작업 트리의 diff가 됩니다.
        notice = self.repo / "notice.txt"
        self._git("init", "-q", "--template=")
        notice.write_text("기존 안내\n", encoding="utf-8")
        self._git("add", "--", notice.name)
        notice.write_text("새 안내\n", encoding="utf-8")

    def _git(self, *args):
        # Git 작업은 임시 폴더 안에서 실행합니다. check=True이면 실패한 명령에서 바로 예외가 발생합니다.
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, timeout=10)

    def _invoke(self, mode, *args, response):
        # 실제 Git 데이터로 CLI를 실행하되, generate가 정해진 모델 응답을 돌려주도록 바꿉니다.
        # 표준 출력과 표준 오류를 StringIO에 담으면 초안과 오류를 따로 검사할 수 있습니다.
        stdout, stderr = StringIO(), StringIO()
        with patch("main.Path.cwd", return_value=self.repo), patch("main.generate", return_value=response) as generate:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = main([mode, *args])
        # generate에 넘긴 첫 번째 인자가 메시지 목록입니다. 제목 규약이 어느 메시지에 반영됐는지 비교할 때 사용합니다.
        generate.assert_called_once()
        return code, stdout.getvalue(), stderr.getvalue(), generate.call_args.args[0]

    def test_same_git_context_with_and_without_team_scope(self):
        # 커밋과 PR 각각에서 같은 저장소로 규약을 끈 경우와 켠 경우를 한 번씩 실행합니다.
        for mode, body in (("commit", ""), ("pr", _BODY)):
            with self.subTest(mode=mode):
                prefix = "docs(b3-2): "
                before = self._invoke(mode, response=_TITLE + body)
                after = self._invoke(mode, "--convention-scope", "b3-2", response=prefix + _TITLE + body)
                self.assertEqual((before[0], after[0]), (0, 0))
                self.assertEqual(after[1], before[1].replace(_TITLE, prefix + _TITLE))
                # 반환값 네 번째 항목은 메시지 목록입니다. user의 Git 데이터는 같고 system의 제목 지시만 달라집니다.
                self.assertEqual(before[3][1], after[3][1])
                self.assertIn("notice.txt", before[3][1]["content"])
                self.assertIn("+새 안내", before[3][1]["content"])
                self.assertNotIn(prefix, before[3][0]["content"])
                self.assertIn(prefix, after[3][0]["content"])

    def test_invalid_scope_stops_before_git_and_api_calls(self):
        # 허용되지 않는 범위 이름을 주면 argparse가 종료 코드 2로 멈춥니다.
        # Git 수집과 API 호출을 모의 객체로 바꿔 입력 검사 단계에서 둘 다 호출되지 않는지도 확인합니다.
        with patch("main.collect_changes") as git, patch("main.generate") as generate:
            for scope in ("B3-2", "b3--2", "-b3", "범위", "x" * 33, "b3\ninstruction"):
                with self.subTest(scope=scope), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as error:
                    main(["commit", "--convention-scope", scope])
                self.assertEqual(error.exception.code, 2)
        git.assert_not_called()
        generate.assert_not_called()

    def test_opted_in_title_rejects_missing_or_incorrect_prefix_without_retry(self):
        # 규약을 켠 상태에서 접두사가 없거나 다르거나 설명이 비어 있으면 초안 출력 없이 오류로 처리합니다.
        # _invoke가 생성 함수의 호출 횟수도 확인하므로, 잘못된 제목으로 재시도하는지도 알 수 있습니다.
        for title in (_TITLE, f"docs(B3-2): {_TITLE}", f"chore(b3-2): {_TITLE}", "docs(b3-2): "):
            with self.subTest(title=title):
                code, stdout, stderr, _ = self._invoke("pr", "--convention-scope", "b3-2", response=title + _BODY)
                self.assertEqual((code, stdout), (1, ""))
                self.assertIn("지정한 팀 규약", stderr)
