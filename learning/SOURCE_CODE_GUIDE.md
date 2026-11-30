# B3-2 소스 코드 해설

앱이 실행되는 순서를 따라 책임과 실제 함수를 짚는다. 아래 링크와 줄 번호는 P13 보완에서 확인한 소스를 가리킨다. 이후 코드가 이동하면 함수 이름으로 찾는다.

~~~mermaid
flowchart LR
    CLI["main(argv)"] --> GIT["collect_changes(path)"]
    GIT --> SEC["prepare_context"]
    SEC --> PROMPT["build_messages"]
    PROMPT --> API["generate"]
    API --> OUT["format_draft"]
    OUT --> HUMAN["stdout에서 사람이 검토"]
    GIT -->|변경 없음| STOP["안내 후 종료 0"]
    API -->|APIError| ERR["stderr와 종료 1"]
    OUT -->|DraftError| ERR
~~~

| 실제 위치 | 읽을 줄과 분기 | 관찰할 값 |
|---|---|---|
| [main.py 16행](../main.py#L16) | `_temperature`, `_positive`, `_convention_scope`가 입력 형식을 제한한다. | 경계값을 넘는 옵션은 Git 전에 종료 `2`. |
| [main.py 36행](../main.py#L36) | `_parser`가 `commit`과 `pr`의 공통 옵션을 바인딩한다. | `-model`, `-temperature`, `-max-tokens`, `-safe-mode`, `--convention-scope`. |
| [main.py 53행](../main.py#L53) | `main`은 수집이 빈 경우 먼저 종료한다. Git 컨텍스트에서 키 문자열과 알려진 비밀 값을 필터링한 뒤 메시지를 만들고 최종 응답을 검사한다. | `OPENAI_API_KEY` 우선, `AI_API_KEY` 호환. 횟수 로그는 요청 시도 1회. |
| [git_context.py 14행](../git_assistant/git_context.py#L14) | `Change`는 두 상태 문자, 새 경로, 선택적 이전 경로로 구성된다. `GitContext`는 변경 튜플과 두 diff를 묶는다. | rename 목적지와 원래 이름, staged/unstaged 출처. |
| [git_context.py 27행](../git_assistant/git_context.py#L27) | `_git`이 인자 목록, 작업 경로, 15초 한도를 고정해 실행한다. stdout의 바이트를 반환하며 오류는 `GitError`로 변환한다. | Git 원문의 stderr를 사용자 오류로 그대로 출력하지 않는다. |
| [git_context.py 53행](../git_assistant/git_context.py#L53) | `_changes`가 `git status --porcelain=v1 -z`의 NUL 구분 레코드를 해석한다. rename은 목적지 다음의 원래 경로를 소비한다. | 공백과 한글을 파일 경계로 오인하지 않는다. |
| [git_context.py 73행](../git_assistant/git_context.py#L73) | `collect_changes`는 루트를 찾아 status를 읽고 두 diff를 수집한다. | `??`만 있으면 경로를 사용하고 diff에는 내용이 없다. |
| [security.py 41행](../git_assistant/security.py#L41) | `_redact_active_key`가 활성 키의 리터럴을 제거한다. `redact`는 PEM, Bearer, 자격증명 대입, 알려진 키와 이메일 패턴을 더 처리한다. | 마스킹은 휴리스틱이며 패턴 밖 값은 별도로 확인해야 한다. |
| [security.py 56행](../git_assistant/security.py#L56) | `_limit_diffs`가 staged 먼저 공동 예산을 쓴다. `prepare_context`는 경로를 마스킹·클립하고 전송 여부를 표시한다. | 최대 diff 10구획·200줄·32,768자, 한 줄 512자, 상태 10행, 경로당 512자. |
| [prompts.py 5행](../git_assistant/prompts.py#L5) | `_SYSTEM`은 Git 데이터의 신뢰 경계와 사실 요약, `_FORMAT`은 명령별 출력 계약을 정한다. | 커밋 1행, PR 3구획. `Why`의 근거가 부족하면 명시한다. |
| [prompts.py 28행](../git_assistant/prompts.py#L28) | `build_messages`가 시스템 텍스트와 사용자 JSON을 분리한다. 옵션을 받으면 고정 유형 및 검증된 scope를 제목 지시에 추가한다. | 같은 데이터에서 규약을 켜도 user 컨텍스트는 같다. |
| [api.py 63행](../git_assistant/api.py#L63) | `generate`는 JSON 및 인증을 구성하고 지정된 HTTPS 주소에 한 번 호출한다. 리디렉션을 따르지 않는다. | `max_completion_tokens`, 30초 소켓 작업 제한, 응답 본문 1 MiB 상한. |
| [api.py 26행](../git_assistant/api.py#L26) | `_http_error`가 대표 상태를 안전한 오류로 바꾼다. `_draft`는 `finish_reason`과 본문을 확인한다. | HTTP 성공이어도 응답 잘림, 거부, 빈 텍스트는 오류. |
| [output.py 14행](../git_assistant/output.py#L14) | `format_draft`가 행 구분을 정리하고 제어문자, 제목, 선택 규약을 검사한다. 커밋 한 줄 또는 PR 헤더·불릿을 검증한다. | 커밋 50자 권장·72자 최대. PR 80자와 세 구획. 형식 보정 범위를 벗어나면 종료 `1`. |
| [tests/test_assistant.py 315행](../tests/test_assistant.py#L315) | T20이 CLI, 실제 로컬 Git, HTTP 전송 Mock을 잇는다. | 로컬 상태와 로컬 bare 원격의 refs가 그대로 유지된다. |
| [tests/test_convention.py 47행](../tests/test_convention.py#L47) | 동일 Git 컨텍스트에 대해 팀 옵션 적용 전후를 비교한다. | 제목 접두사와 시스템 메시지 차이가 생긴다. |

`main`은 `collect_changes`가 돌려준 `GitContext`를 `prepare_context`와 `build_messages`에 전달한 뒤 `generate`에 메시지와 옵션을 넘긴다. 이 경계 덕분에 Git 수집의 변경은 T03·T04에서 로컬 저장소로 검증하고, API 전송은 HTTP Mock으로 독립 검증할 수 있다. T20은 경계를 연결한 실행과 Git 상태 보존을 확인한다. [시험 보고](../docs/TEST_REPORT.md)

`_parser`에서 읽은 `-model`, `-temperature`, `-max-tokens`는 `generate`에서 각각 `model`, `temperature`, `max_completion_tokens`로 전송한다. 옵션으로 분리하면 코드 수정 없이 모델 지원 범위와 출력 예산에 맞춰 실행 조건을 기록하고 비교할 수 있다. T15~T17은 요청 필드와 Mock 오류 처리를 확인한다. [실험 기록](../docs/EXPERIMENT.md)

## 한 번의 호출을 데이터로 추적

`notice.txt`의 상태가 ` M`이고 unstaged diff에 `+새 안내`가 있다고 가정한다. `Change(" M", "notice.txt")`는 안전 모드 경로 검사를 통과하고 다음과 같은 자료가 된다. 아래는 구조를 보여주는 축약 예시다.

~~~json
{
  "changes": [{"status": " M", "path": "notice.txt"}],
  "staged_diff": "",
  "unstaged_diff": "+새 안내\n",
  "context_limited": false
}
~~~

`build_messages("pr", context)`는 `user.content`에 이 데이터를 넣고 `system.content`에 지시를 넣는다. `generate`는 전송 결과 중 완결된 모델 텍스트를 반환한다. `format_draft`는 `## Why`, `## What`, `## How to Test`를 찾고 각 아래의 비어 있지 않은 불릿을 확인한다. 구조가 맞는 `What`이라도 실제 변경과 비교해야 한다. HTTP Mock으로 관측한 실행과 비교할 수 있다. [B02 전후 비교](../evidence/logs/p10-b02.txt)

## 의사코드로 다시 읽기

~~~text
옵션을 파싱한다
Git 변경을 수집한다
변경이 비어 있으면 안내하고 종료한다
환경에서 키를 확인한다
전송할 Git 문맥을 정제한다
정해진 역할과 형식으로 프롬프트를 만든다
API에 초안 요청을 한 번 시도한다
응답의 민감정보를 보호한 뒤 형식을 정규화하고 검증한다
검증에 성공하면 초안을 출력하고, 실패하면 stderr와 종료 코드 1을 반환한다
~~~

`format_draft`는 한 번 받아 온 응답의 줄바꿈, 공백, 완전한 바깥 코드 펜스와 불릿 표식을 정리한다. 누락된 구조나 제목 규칙 위반은 `DraftError`로 알린다. 이 방식은 사실을 다시 생성하거나 원문을 임의로 잘라 바꿀 위험을 줄이고, 추가 호출에 드는 비용과 시간을 아낀다. T10·T12~T14는 규칙 경계를, T19는 실패 뒤 추가 요청이 없는 동작을 확인한다. [시험 보고](../docs/TEST_REPORT.md)

## 디버깅과 수정

- T02로 실패가 Git 루트 탐색에서 시작되는지 확인하고 T07~T08로 인증·네트워크 오류의 구획을 구분한다. 키 또는 HTTP 원문을 디버그 로그에 추가할 필요가 없다.
- 형식만 실패하면 T10~T14에 대응하는 작은 입력으로 출력 경계를 재현한다. 전송량 변경은 T18과 B03의 두 모드를 비교한다.
- 프롬프트 표현은 `prompts.py`, 출력 계약은 `output.py`, 호출 실패 진단은 `api.py`에서 바꾼다. 공통 규칙을 바꿀 때 이중 불일치가 생기는지 시험한다.
- LAB17의 별도 사본에서 새 유형을 추가하고 프롬프트 지시와 검증기를 함께 수정한다. 기존 유형을 허용하는 이유와 새로운 입력이 지켜야 할 제목 경계를 설명한다.

[실습 안내](LAB_GUIDE.md) · [시험 보고](../docs/TEST_REPORT.md)
