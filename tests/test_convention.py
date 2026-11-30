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


_TITLE = "상태 안내 문구 갱신"
_BODY = "\n\n## Why\n- 안내를 명확히 하기 위해\n\n## What\n- 상태 문구 수정\n\n## How to Test\n- 새 문구 확인"


class ConventionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        environment["OPENAI_API_KEY"] = "synthetic-b02-authentication-fixture"
        environment_patch = patch.dict(os.environ, environment, clear=True)
        environment_patch.start()
        self.addCleanup(environment_patch.stop)
        notice = self.repo / "notice.txt"
        self._git("init", "-q", "--template=")
        notice.write_text("기존 안내\n", encoding="utf-8")
        self._git("add", "--", notice.name)
        notice.write_text("새 안내\n", encoding="utf-8")

    def _git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, timeout=10)

    def _invoke(self, mode, *args, response):
        stdout, stderr = StringIO(), StringIO()
        with patch("main.Path.cwd", return_value=self.repo), patch("main.generate", return_value=response) as generate:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = main([mode, *args])
        generate.assert_called_once()
        return code, stdout.getvalue(), stderr.getvalue(), generate.call_args.args[0]

    def test_same_git_context_with_and_without_team_scope(self):
        for mode, body in (("commit", ""), ("pr", _BODY)):
            with self.subTest(mode=mode):
                prefix = "docs(b3-2): "
                before = self._invoke(mode, response=_TITLE + body)
                after = self._invoke(mode, "--convention-scope", "b3-2", response=prefix + _TITLE + body)
                self.assertEqual((before[0], after[0]), (0, 0))
                self.assertEqual(after[1], before[1].replace(_TITLE, prefix + _TITLE))
                self.assertEqual(before[3][1], after[3][1])
                self.assertIn("notice.txt", before[3][1]["content"])
                self.assertIn("+새 안내", before[3][1]["content"])
                self.assertNotIn(prefix, before[3][0]["content"])
                self.assertIn(prefix, after[3][0]["content"])

    def test_invalid_scope_stops_before_git_and_api_calls(self):
        with patch("main.collect_changes") as git, patch("main.generate") as generate:
            for scope in ("B3-2", "b3--2", "-b3", "범위", "x" * 33, "b3\ninstruction"):
                with self.subTest(scope=scope), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as error:
                    main(["commit", "--convention-scope", scope])
                self.assertEqual(error.exception.code, 2)
        git.assert_not_called()
        generate.assert_not_called()

    def test_opted_in_title_rejects_missing_or_incorrect_prefix_without_retry(self):
        for title in (_TITLE, f"docs(B3-2): {_TITLE}", f"chore(b3-2): {_TITLE}", "docs(b3-2): "):
            with self.subTest(title=title):
                code, stdout, stderr, _ = self._invoke("pr", "--convention-scope", "b3-2", response=title + _BODY)
                self.assertEqual((code, stdout), (1, ""))
                self.assertIn("지정한 팀 규약", stderr)
