# B3-2 따라하기 실습

LAB01~18을 같은 Bash 세션에서 순서대로 실행한다. LAB01~17은 로컬 임시 저장소와 Mock을 사용한다. LAB18의 실제 API 호출과 GitHub 반영은 각각 승인 범위를 확인한다. 각 확인문제는 실습 이해를 점검하는 활동이다. 실제 결과 칸은 학습자가 채운다.

B3-2 소스 체크아웃의 루트에서 시작한다. `main.py`가 없으면 구현이 포함된 버전을 확보한다.

~~~bash
B32_SRC="$(pwd -P)"
B32_LABS="$(mktemp -d /tmp/b32-labs.XXXXXX)"
export B32_SRC B32_LABS
export PYTHONDONTWRITEBYTECODE=1
test -f "$B32_SRC/main.py"
~~~

## LAB01 환경 확인

- **목표** Python·Git의 버전과 소스 경로 확인.
- **준비** 공통 준비를 마친 Bash 세션.
- **복사 가능한 명령**

  ~~~bash
  python3 --version
  python3 -c 'import sys; assert sys.version_info >= (3, 10), sys.version'
  git --version
  git -C "$B32_SRC" rev-parse --show-toplevel
  ~~~

- **단계별 설명** Python 버전 하한을 확인하고 Git 루트를 소스 위치와 대조한다.
- **예상 결과** Python 3.10 이상과 설치된 Git 버전 및 소스 루트가 출력된다.
- **실제 결과** 직접 기록 □ Python / Git / 루트.
- **오류 해결** `command not found`이면 PATH와 설치 상태를 확인한다.
- **확인문제** 저장소 루트와 Python 실행기 경로의 역할을 각각 말해 본다.

## LAB02 가상환경

- **목표** 분리된 Python으로 CLI 도움말을 실행.
- **준비** LAB01을 마친 Bash 세션. 새 세션이라면 B3-2 소스 저장소 안에서 시작한다.
- **복사 가능한 명령**

  ~~~bash
  B32_SRC="${B32_SRC:-$(git rev-parse --show-toplevel)}" &&
  test -f "$B32_SRC/main.py" &&
  B32_LABS="${B32_LABS:-$(mktemp -d /tmp/b32-labs.XXXXXX)}" &&
  python3 -m venv --without-pip "$B32_LABS/venv" && {
    B32_PY="$B32_LABS/venv/bin/python"
    export B32_SRC B32_LABS B32_PY PYTHONDONTWRITEBYTECODE=1

    b32_test() {
      PYTHONPATH="$B32_SRC/tests:$B32_SRC" "$B32_PY" -m unittest -v "$@"
    }

    "$B32_PY" -c 'import sys; print(sys.prefix); assert sys.prefix != sys.base_prefix' &&
    "$B32_PY" "$B32_SRC/main.py" --help
  }
  ~~~

- **단계별 설명** 공통 준비에서 설정한 경로를 재사용한다. `B32_SRC`가 비어 있으면 Git 저장소 루트를 찾고, `B32_LABS`가 비어 있으면 `/tmp`에 새 실습 디렉터리를 만든다. 가상환경을 만든 뒤 `b32_test` 함수를 정의하고 CLI 도움말을 출력한다.
- **예상 결과** 가상환경 경로와 `commit`, `pr`가 표시된다.
- **실제 결과** 직접 기록 □ venv 경로 / 도움말.
- **오류 해결** `Permission denied: '/venv'`가 나오면 `B32_LABS`가 비어 있던 것이다. 저장소 안에서 위 블록 전체를 다시 실행한다. 일반 venv에서 ensurepip가 없어 실패하면 여기처럼 `--without-pip`을 사용한다.
- **확인문제** 이 앱의 실행에 pip 설치가 필요 없는 이유를 말한다.

## LAB03 로컬 복제

- **목표** 실제 Git 원본과 복제본의 관계 확인.
- **준비** LAB02와 빈 임시 작업 영역.
- **복사 가능한 명령**

  ~~~bash
  git init --quiet --template= "$B32_LABS/origin"
  printf '기존 안내\n' > "$B32_LABS/origin/notice.txt"
  git -C "$B32_LABS/origin" add -- notice.txt
  git -C "$B32_LABS/origin" -c user.name='B32 Fixture' \
    -c user.email='fixture@example.invalid' commit --quiet -m '초기 안내'
  git clone --quiet -- "$B32_LABS/origin" "$B32_LABS/repo"
  git -C "$B32_LABS/repo" log -1 --format='%s'
  ~~~

- **단계별 설명** 임시 원본에 합성 커밋을 만든 뒤 로컬 경로를 복제한다.
- **예상 결과** 복제본의 마지막 커밋이 `초기 안내`로 보인다.
- **실제 결과** 직접 기록 □ 원본 / 복제본 / 제목.
- **오류 해결** 대상 경로가 이미 있으면 공통 준비부터 새 임시 경로로 진행한다.
- **확인문제** 복제본을 편집했을 때 원본의 작업 파일이 바로 바뀌는지 설명한다.

## LAB04 파일 변경 상태

- **목표** staged·unstaged·untracked 상태 구별.
- **준비** LAB03의 복제본.
- **복사 가능한 명령**

  ~~~bash
  printf '스테이징된 안내\n' > "$B32_LABS/repo/notice.txt"
  git -C "$B32_LABS/repo" add -- notice.txt
  printf '작업 트리 안내\n' > "$B32_LABS/repo/notice.txt"
  printf '미추적 파일의 합성 본문\n' > "$B32_LABS/repo/untracked.txt"
  git -C "$B32_LABS/repo" status --short
  ~~~

- **단계별 설명** 파일을 인덱스에 추가한 뒤 작업 사본을 다시 고치고 별도 미추적 파일을 둔다.
- **예상 결과** `MM notice.txt`와 `?? untracked.txt`가 보인다.
- **실제 결과** 직접 기록 □ 상태 행 두 개.
- **오류 해결** ` M`만 보이면 LAB03~04의 파일 쓰기와 add 순서를 확인한다.
- **확인문제** `MM`의 첫째 문자와 둘째 문자가 나타내는 대상을 설명한다.

## LAB05 두 Git diff

- **목표** 인덱스와 작업 트리의 수정 줄 대조.
- **준비** LAB04의 `MM` 상태.
- **복사 가능한 명령**

  ~~~bash
  git -C "$B32_LABS/repo" --no-pager diff --cached -- notice.txt
  git -C "$B32_LABS/repo" --no-pager diff -- notice.txt
  ~~~

- **단계별 설명** 첫 명령은 커밋과 인덱스를, 다음은 인덱스와 작업 트리를 비교한다.
- **예상 결과** 추가 줄이 `스테이징된 안내`와 `작업 트리 안내`로 다르다.
- **실제 결과** 직접 기록 □ 두 추가 줄 / 비교 기준.
- **오류 해결** 패치가 비어 있으면 상태와 경로가 일치하는지 확인한다.
- **확인문제** 다음 커밋에 들어갈 안내 문구를 고른다.

## LAB06 Python Git 수집

- **목표** `GitContext`에서 상태와 두 패치 확인.
- **준비** LAB02 실행기와 LAB04의 합성 변경.
- **복사 가능한 명령**

  ~~~bash
  PYTHONPATH="$B32_SRC" "$B32_PY" - <<'PY'
  import os
  from pathlib import Path
  from git_assistant.git_context import collect_changes

  context = collect_changes(Path(os.environ["B32_LABS"]) / "repo")
  for change in context.changes:
      print(repr(change.status), change.path)
  print("--- staged ---", context.staged_diff, sep="\n")
  print("--- unstaged ---", context.unstaged_diff, sep="\n")
  assert "합성 본문" not in context.staged_diff + context.unstaged_diff
  PY
  ~~~

- **단계별 설명** 수집 함수에서 받은 `Change` 행과 두 diff를 읽는다.
- **예상 결과** 미추적 경로는 보이지만 그 내용은 두 diff에 없다.
- **실제 결과** 직접 기록 □ 상태 / 패치의 추가 줄.
- **오류 해결** 모듈을 찾지 못하면 `B32_SRC`와 `PYTHONPATH`를 확인한다.
- **확인문제** 미추적 파일의 변경 목적을 모델이 모를 수 있는 이유를 설명한다.

## LAB07 REST API 요청 경계

- **목표** 인증과 모델 선택의 실패 흐름 확인.
- **준비** LAB02의 시험 함수.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T07_auth_errors_do_not_print_sensitive_details \
    test_assistant.AssistantTests.test_T17_default_override_and_unavailable_model_diagnostic
  ~~~

- **단계별 설명** T07은 HTTP 401·403 Mock, T17은 기본·지정 모델과 404 Mock을 사용한다.
- **예상 결과** 두 테스트가 통과하고 진단에 인증 값이 드러나지 않는다. [P08 로그](../evidence/logs/p08-unittest.txt)
- **실제 결과** 직접 기록 □ 시험 이름 / 종료 코드.
- **오류 해결** import 오류면 시험 함수에 지정한 경로를 확인한다.
- **확인문제** 인증 헤더와 JSON의 모델 필드가 각각 무슨 일을 하는지 설명한다.

## LAB08 프롬프트와 문맥

- **목표** 시스템 지시와 데이터 메시지 구분.
- **준비** LAB06의 합성 Git 문맥.
- **복사 가능한 명령**

  ~~~bash
  PYTHONPATH="$B32_SRC" "$B32_PY" - <<'PY'
  import os
  from pathlib import Path
  from git_assistant.git_context import collect_changes
  from git_assistant.prompts import build_messages
  from git_assistant.security import prepare_context

  repo = Path(os.environ["B32_LABS"]) / "repo"
  context = prepare_context(collect_changes(repo), safe_mode=True, api_key="")
  for message in build_messages("pr", context):
      print(message["role"], message["content"], sep="\n")
  PY
  ~~~

- **단계별 설명** 안전 정책을 적용한 Git 데이터를 역할별 메시지로 만든다.
- **예상 결과** `system`에 출력 계약, `user`에 변경 JSON이 들어간다.
- **실제 결과** 직접 기록 □ 역할별 내용.
- **오류 해결** 문맥이 비어 있으면 LAB04의 임시 경로와 변경 상태를 확인한다.
- **확인문제** 파일에 적힌 지시가 시스템 쪽에 들어가지 않는 경계를 가리킨다.

## LAB09 커밋 초안

- **목표** 합성 변경과 한 줄 제목의 관련성 확인.
- **준비** LAB02의 시험 함수.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T09_commit_title_matches_synthetic_change \
    test_assistant.AssistantTests.test_T10_commit_title_boundaries
  ~~~

- **단계별 설명** T09에서 Mock 제목을 변경과 대조하고 T10에서 권장·최대 길이를 살핀다.
- **예상 결과** 50자 이하 허용, 51~72자 경고 후 출력, 73자 실패가 확인된다. [시험 보고](../docs/TEST_REPORT.md)
- **실제 결과** 직접 기록 □ 각 길이 판정.
- **오류 해결** 제목에 Markdown 표식과 추가 행이 있는지 확인한다.
- **확인문제** 50자 권장과 72자 상한의 차이를 설명한다.

## LAB10 PR 초안

- **목표** 제목과 Why·What·How to Test 확인.
- **준비** LAB09까지 실습 완료.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T11_pr_title_and_body_match_synthetic_change
  sed -n '/=== pr /,/=== 규약 /p' "$B32_SRC/evidence/logs/p10-b02.txt"
  ~~~

- **단계별 설명** T11을 실행한 다음 동일한 Git 자료로 기록된 PR 화면의 제목과 본문을 읽는다.
- **예상 결과** 한 줄 제목과 세 헤더 아래에 각각 불릿이 있다.
- **실제 결과** 직접 기록 □ 세 헤더와 불릿의 목적.
- **오류 해결** 헤더의 철자와 순서, 불릿 내용을 검사한다.
- **확인문제** 시험 제안과 실행 완료를 증명하는 자료를 구별한다.

## LAB11 API 파라미터

- **목표** 동일 diff에서 온도 또는 출력 토큰 한도 비교.
- **준비** LAB07과 LAB08.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T15_temperature_request_field_exp01_through_exp03 \
    test_assistant.AssistantTests.test_T16_max_tokens_request_field_exp04_through_exp06
  cat "$B32_SRC/docs/EXPERIMENT.md"
  ~~~

- **단계별 설명** 조건별로 바꾸는 필드 하나와 고정하는 나머지 요청 데이터를 확인한다.
- **예상 결과** EXP01~06의 Mock 요청 매핑을 확인한다. 실제 모델의 품질·시간·비용은 미관측이다.
- **실제 결과** 직접 기록 □ 독립변수 / 통제변수 / 측정 계획.
- **오류 해결** CLI `-max-tokens`의 REST 필드는 `max_completion_tokens`다.
- **확인문제** 실제 승인 후 어떤 관측값을 반복마다 기록할지 정리한다.

## LAB12 출력 검증

- **목표** 제목 길이, 헤더, 불릿의 계약 확인.
- **준비** LAB10에서 본 PR 출력.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T12_pr_title_boundary_and_single_line \
    test_assistant.AssistantTests.test_T13_pr_requires_ordered_unique_headings \
    test_assistant.AssistantTests.test_T14_each_pr_section_requires_nonempty_bullet
  ~~~

- **단계별 설명** HTTP 호출 없이 경계값과 비정상 구조에 대한 포맷터의 반응을 살핀다.
- **예상 결과** 정상 형식은 정규화되고 계약 위반은 `DraftError`가 된다.
- **실제 결과** 직접 기록 □ 실패 세 종류와 허용 사례.
- **오류 해결** 줄바꿈, 헤더 순서, 마커만 있는 불릿을 확인한다.
- **확인문제** 누락된 테스트 정보를 후처리로 만들지 않는 이유를 설명한다.

## LAB13 안전 모드

- **목표** 합성 패턴과 전송량의 OFF·ON 차이 확인.
- **준비** 실제 비밀 파일을 실습 소스로 쓰지 않는다.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T18_safe_mode_and_prompt_data_boundary
  cat "$B32_SRC/evidence/logs/p10-b03.txt"
  ~~~

- **단계별 설명** 활성 키와 추가로 감지하는 패턴의 처리를 구별하고 두 모드의 크기를 비교한다.
- **예상 결과** B03의 합성 diff는 OFF 403줄, ON 200줄이다. 대표 패턴 세 가지가 ON에서 가려진다.
- **실제 결과** 직접 기록 □ 패턴 / 줄 수 / 활성 키.
- **오류 해결** 패턴으로 인식되지 않는 기밀을 별도로 검토한다. [보안 정책](../docs/SECURITY.md)
- **확인문제** 마스킹 후에도 전송 문맥을 검토해야 하는 이유를 설명한다.

## LAB14 오류 해결

- **목표** 실행 오류를 종료 코드와 짧은 진단으로 판단.
- **준비** LAB04의 임시 변경과 LAB02의 시험 함수.
- **복사 가능한 명령**

  ~~~bash
  (
    cd "$B32_LABS/repo" || exit
    status=0
    env -u OPENAI_API_KEY -u AI_API_KEY "$B32_PY" "$B32_SRC/main.py" commit || status=$?
    printf 'exit=%s\n' "$status"
  )
  b32_test test_assistant.AssistantTests.test_T08_network_timeout_and_rate_limit
  ~~~

- **단계별 설명** 키 없는 실제 CLI 진단과 Mock의 네트워크·타임아웃·제한 진단을 비교한다.
- **예상 결과** 키 누락은 API 호출 없이 `exit=1`로 끝난다. T08의 분류도 구별된다.
- **실제 결과** 직접 기록 □ stderr 요약 / 종료 코드.
- **오류 해결** 키 검사 전에 Git 오류가 나타나면 현재 위치와 변경 여부를 확인한다.
- **확인문제** 키 누락과 네트워크 실패에 대한 첫 확인 방법을 정리한다.

## LAB15 통합 실행

- **목표** CLI의 입출력과 Git 참조 유지 확인.
- **준비** LAB07과 LAB09~10.
- **복사 가능한 명령**

  ~~~bash
  b32_test test_assistant.AssistantTests.test_T20_mock_transport_e2e_leaves_local_and_remote_refs_unchanged
  ~~~

- **단계별 설명** 테스트는 실제 로컬 Git·bare 원격, CLI 호출과 Mock 전송을 잇는다.
- **예상 결과** 로컬과 원격 refs 및 인덱스가 유지된다. [시험 보고](../docs/TEST_REPORT.md)
- **실제 결과** 직접 기록 □ 실제 구간 / Mock 지점 / 종료 코드.
- **오류 해결** Git 오류는 임시 디렉터리와 테스트의 Git 실행 설정을 확인한다.
- **확인문제** 이 종단 간 시험으로 실제 API 인증을 입증할 수 없는 이유를 설명한다.

## LAB16 회귀 시험

- **목표** 시험 ID와 기준 응답을 연결.
- **준비** B3-2 소스 및 LAB02 실행기.
- **복사 가능한 명령**

  ~~~bash
  (cd "$B32_SRC" && "$B32_PY" -m unittest discover -s tests -v)
  ~~~

- **단계별 설명** T01~T20과 B02 행동 시험을 로컬에서 실행한다.
- **예상 결과** 현재 소스의 단위·통합 시험이 통과한다. 이전 P08 로그는 20건의 실행을 기록했다. [P08 로그](../evidence/logs/p08-unittest.txt)
- **실제 결과** 직접 기록 □ 시험 수 / 실패 ID / 종료 코드.
- **오류 해결** 실패 ID를 소스 위치에 연결하고 `b32_test`로 범위를 좁힌다.
- **확인문제** 내부 시험과 공식 평가의 증빙 차이를 설명한다.

## LAB17 컨벤션 직접 수정

- **목표** 새 학습 유형을 프롬프트와 검증기에 함께 연결.
- **준비** 임시 학습 사본을 쓰고 원본 B02 규칙을 확인한다. [B02 로그](../evidence/logs/p10-b02.txt)
- **복사 가능한 명령**

  ~~~bash
  b32_test test_convention
  B32_EXT="$(mktemp -d "$B32_LABS/extension.XXXXXX")"
  cp -R "$B32_SRC/git_assistant" "$B32_EXT/"
  (
    cd "$B32_EXT" || exit
    "$B32_PY" - <<'PY'
  from pathlib import Path

  for path, old, new in (
      ("git_assistant/output.py", "(?:feat|fix|docs)", "(?:feat|fix|docs|refactor)"),
      ("git_assistant/prompts.py", "or 'docs({convention_scope}): ', ",
       "'docs({convention_scope}): ', or 'refactor({convention_scope}): ', "),
  ):
      file = Path(path)
      text = file.read_text(encoding="utf-8")
      assert old in text, file
      file.write_text(text.replace(old, new, 1), encoding="utf-8")

  from git_assistant.output import format_draft
  from git_assistant.prompts import build_messages

  messages = build_messages("commit", {}, convention_scope="b3-2")
  assert "refactor(b3-2): " in messages[0]["content"]
  stdout, warning = format_draft("commit", "refactor(b3-2): 학습 사본 확인", convention_scope="b3-2")
  print(stdout)
  assert warning is None
  PY
  )
  ~~~

- **단계별 설명** B02 기준을 확인한 다음 사본의 프롬프트와 포맷터를 함께 바꾼다.
- **예상 결과** 학습 사본에서 `refactor(b3-2): 학습 사본 확인`이 출력된다.
- **실제 결과** 직접 기록 □ 사본 변경 두 줄 / 콘솔 출력.
- **오류 해결** 기존 표현이 다르면 `build_messages`와 `format_draft`를 찾아 비교한다. [코드 해설](SOURCE_CODE_GUIDE.md)
- **확인문제** 프롬프트만 바꾸고 포맷터를 그대로 두면 생기는 결과를 설명한다.

## LAB18 GitHub 제출과 실제 PR

- **목표** B01 증빙과 제출 권한 확인.
- **준비** 실제 생성과 게시의 승인 범위, 대상과 키·비용 한도를 확인한다. 현재 실제 API 및 B01 실행 증빙은 대기 중이다.
- **복사 가능한 명령**

  ~~~bash
  git -C "$B32_SRC" status --short
  git -C "$B32_SRC" diff --check
  git -C "$B32_SRC" log -1 --format='%h %s'

  # 실제 호출은 승인된 세션에서만 두 변수를 명시해 실행한다.
  if [ "${B32_LIVE_APPROVED:-no}" = yes ]; then
    (
      test -n "${B32_APPROVED_REPO:-}" || exit 1
      cd "$B32_APPROVED_REPO" || exit
      git status --short
      git --no-pager diff --cached
      git --no-pager diff
      read -rsp '변경을 검토한 뒤 승인된 OpenAI API 키 입력: ' OPENAI_API_KEY || exit 1
      printf '\n'
      export OPENAI_API_KEY
      "$B32_PY" "$B32_SRC/main.py" commit -safe-mode &&
        "$B32_PY" "$B32_SRC/main.py" pr -safe-mode
    )
  else
    printf '실제 호출 승인 대기\n'
  fi
  ~~~

- **단계별 설명** 로컬 검토 뒤, API와 대상이 승인된 경우 검토한 합성 변경으로 초안을 생성한다. 게시가 허용된 경우 사람이 초안을 편집하고 승인된 브랜치를 지정 원격에 올린다. GitHub 웹에서 PR을 열고 실제 링크, 두 초안, 수정 이유 5~10줄을 승인된 위치에 남긴다.
- **예상 결과** 승인 전은 로컬 확인과 대기 표시다. 승인 후에는 실행 결과와 사람이 실제 등록한 PR 링크를 기록한다.
- **실제 결과** 직접 기록 □ 승인 / 실제 API 인증·종료 코드 / 사람 검토 / 실제 PR 링크.
- **오류 해결** 401/403은 키와 권한, 429는 사용량 한도, PR 접근 실패는 원격의 권한을 확인한다.
- **확인문제** 초안, push, PR 게시의 각 단계에서 사람이 해야 할 결정을 설명한다.

[학습자 기록지](LEARNING_CHECKLIST.md) · [이론 교재](THEORY_BOOK.md) · [프로젝트 README](../README.md)
