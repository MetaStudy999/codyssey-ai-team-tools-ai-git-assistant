# B3-2 요구 분석 및 상세 설계

프로젝트 루트에서 Git 작업 트리를 읽고, 변경 요약을 커밋 메시지 또는 PR 초안으로 제시한다. Git 변경 수집, 외부 REST 호출, 출력 형식 검증은 [RTM](TRACEABILITY.md)의 R01~R06 및 C01~C02에 연결한다. 사용자 A는 커밋 제목을 복사해 로컬 커밋에 사용한다. 사용자 B는 PR 제목과 본문을 검토한 후 웹에서 직접 작성한다.

```mermaid
flowchart LR
  User[학습자 또는 리뷰어] --> CLI[main.py · CLI]
  Git[(Git 인덱스 및 작업 트리)] --> Collect[Git status 및 diff 수집]
  CLI --> Collect --> Policy[컨텍스트 마스킹 및 범위]
  Policy --> Prompt[커밋 또는 PR 프롬프트]
  Prompt --> REST[JSON · AI REST API]
  REST --> Mask[응답 마스킹]
  Mask --> Validate[응답 정규화 및 형식 검증]
  Validate --> Result{형식 검증 통과}
  Result -->|예| User
  Result -->|아니요| Error[오류 종료]
```

```mermaid
sequenceDiagram
  participant U as 사용자
  participant C as CLI
  participant G as Git 수집부
  participant A as API 클라이언트
  participant O as 출력 검증부
  U->>C: commit 또는 pr 및 옵션
  C->>G: 현재 작업 디렉터리
  G-->>C: 상태 목록, staged 패치, unstaged 패치
  alt 변경 없음
    C-->>U: 안내 후 종료 0
  else 변경 있음
    C->>C: 키 확인, 전송 정책 및 프롬프트 구성
    C->>A: 메시지와 생성 옵션, POST 1회
    A-->>C: 생성 텍스트 또는 정제된 오류
    opt 생성 텍스트 수신
      C->>O: 마스킹한 텍스트
      O-->>C: 정규화·검증된 초안 또는 형식 오류
    end
    C-->>U: 검토할 초안 또는 오류
  end
```

## S01 Git 수집과 AI API 호출 분리

관심사 분리(SoC)와 단일 책임 원칙(SRP)에 따라 로컬 Git 읽기와 외부 HTTP 통신을 별도 모듈에 둔다. Git 명령·출력 해석과 HTTP 인증·응답 처리를 각각 한 모듈에 모아 응집도를 높인다. 두 모듈은 서로의 함수나 자료형을 직접 참조할 필요가 없어 결합도가 낮다. Git 명령이나 상태 해석의 변경은 수집부에, 모델·제공자에 맞춘 요청 변경은 API 경계에 집중할 수 있다. 장애도 `GitError`, `APIError`, `DraftError`로 발생 경계를 구분할 수 있어 유지보수와 기능 개선에 드는 조사 범위가 줄어든다.

| 모듈·인터페이스 | 책임과 데이터 경계 |
|---|---|
| `git_context.py`의 `collect_changes(path) → GitContext` | 작업 트리 루트, 상태·경로 목록, staged·unstaged 패치를 수집한다. 미추적 파일은 경로만 읽는다. |
| `security.py`의 `prepare_context(changes, *, safe_mode, api_key)` | `GitContext`를 프롬프트용 딕셔너리로 바꾸고 키를 마스킹한다. 안전 모드에서 추가 마스킹과 전송 범위 제한을 적용한다. |
| `prompts.py`의 `build_messages(mode, context, *, convention_scope=None)` | 커밋·PR 형식 지시를 `system` 메시지로, Git 데이터를 `user` 메시지의 JSON으로 구성한다. Git 파일에 포함된 문구를 신뢰할 수 없는 데이터로 취급하도록 모델에 지시한다. |
| `api.py`의 `generate(messages, *, api_key, model, temperature, max_tokens) → str` | Bearer 인증을 사용한 JSON POST 1회, 모델 옵션 전달, 응답 유효성 검사와 초안 텍스트 추출을 담당한다. |
| `output.py`의 `format_draft(mode, text, *, convention_scope=None)` | 반환된 텍스트의 공백·표식을 정리하고 제목 길이와 PR 구획을 검사해 터미널 초안과 선택적 경고를 반환한다. 프롬프트의 형식 요구를 실행 코드에서 확인하는 경계다. |
| `main.py`의 `main(argv=None) → int` | CLI 옵션을 해석하고 위 모듈에 입력을 전달한다. 초안은 stdout에, 진단은 stderr에 출력한다. 종료 코드 `0`은 정상 초안 또는 변경 없음, `1`은 실행 실패, `2`는 CLI 입력 오류다. |

분리 비용은 `GitContext`, 컨텍스트 JSON, 역할별 메시지 같은 전달 구조와 인터페이스를 함께 관리해야 한다는 점이다. 경계마다 입력과 출력을 확인하고, 통합 시험에서 파이프라인 전체를 점검한다. T03·T04는 실제 임시 Git 작업 트리에서 상태·이름 변경과 staged·unstaged 패치를 네트워크 없이 검증한다. API 시험은 `urllib` HTTP Mock으로 JSON과 오류를 확인한다. T20은 실제 Git과 HTTP Mock을 연결해 커밋·PR 초안이 생성되고 로컬 HEAD·인덱스·원격 refs가 보존되는지 확인했다. [기존 시험 결과](TEST_REPORT.md) · [T03·T04·T20 구현](../tests/test_assistant.py)

## S03 API 파라미터를 CLI 옵션으로 제공한 이유

`commit`과 `pr`은 `-model`, `-temperature`, `-max-tokens`와 `-safe-mode`를 받는다. 명령에 생성 조건을 남기면 소스 수정 없이 사용 목적에 맞춰 초안의 표현과 출력 예산을 조정하고, 같은 명령으로 비교 조건을 투명하게 공유하고 재현할 수 있다.

| CLI 옵션 | 기본값·검사 | 쓰임과 REST 필드 |
|---|---|---|
| `-model` | `gpt-5.4-mini`, 공백뿐인 값 거부 | 모델별 기능과 파라미터 호환성에 맞춰 모델을 선택한다. `model`로 전달한다. |
| `-temperature` | `0.3`, 0.0~2.0 | 표준화된 제목과 다양한 표현 사이에서 목적에 맞게 샘플링 조건을 정한다. `temperature`로 전달한다. |
| `-max-tokens` | `300`, 양의 정수 | 커밋 한 줄이나 PR 세 구획에 필요한 생성 여유를 두고 최대 출력 사용량과 비용을 관리한다. `max_completion_tokens`로 전달한다. |

CLI가 값을 받아도 공급자가 지원하는 범위는 모델과 설정에 따라 달라진다. 기본 모델 `gpt-5.4-mini`의 기본 추론 설정은 `none`이며 프로젝트는 별도 추론 설정을 보내지 않는다. 모델을 지정할 때 Chat Completions와 `temperature`, `max_completion_tokens`의 지원 여부와 프로젝트 키의 모델 접근 권한을 확인한다. [OpenAI 모델 문서](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [파라미터 호환성](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.4) · [Chat Completions 요청 명세](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)

아래 명령은 같은 작업 트리에서 각 쌍의 옵션 하나만 바꾸는 예시다. 첫 쌍에서는 표현의 차이, 둘째 쌍에서는 PR 본문의 완결성과 잘림 여부를 비교한다.

```bash
python main.py commit -temperature 0.2 -max-tokens 300 -safe-mode
python main.py commit -temperature 0.7 -max-tokens 300 -safe-mode

python main.py pr -temperature 0.3 -max-tokens 100 -safe-mode
python main.py pr -temperature 0.3 -max-tokens 500 -safe-mode
```

같은 Git diff와 상태, 모델, 프롬프트, 안전 모드를 고정하면 여러 변수의 영향이 섞이는 것을 줄일 수 있다. 재현되는 것은 명령과 비교 조건이다. 같은 조건의 반복 실행에서도 생성 문구가 달라질 수 있다. 기존 T15·T16은 EXP01~EXP06의 요청 필드 매핑을, T17은 기본·지정 모델 값과 사용 불가 모델 오류를 HTTP Mock으로 확인했다. EXP01~EXP06의 실제 모델 출력과 비용은 미관측이다. 위 커밋 비교의 `0.2`는 별도 실행 예시에 쓰는 값이며 EXP01의 낮은 온도 조건은 `0.0`이다. [실험 설계](EXPERIMENT.md) · [기존 시험 결과](TEST_REPORT.md)

## K01 temperature의 영향과 기본값

생성 온도(temperature)는 모델이 다음 토큰을 선택할 때 사용하는 확률 분포에 영향을 주는 샘플링 파라미터다. 일반적으로 낮은 값에서는 확률이 높은 선택지에 더 집중해 비슷한 표현이 나오기 쉽고, 높은 값에서는 다른 선택지가 선택될 가능성이 커져 표현이 다양해질 수 있다. 낮은 값에서도 반복 결과가 달라지거나 사실 오류가 나올 수 있다. 온도를 높인 뒤 정확성이나 창의성이 나아졌는지는 개별 초안으로 판단한다. [샘플링 파라미터 명세](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)

| 설정 예시 | 일반적인 기대 효과 | 고려사항 |
|---|---|---|
| `0.0` | 확률이 높은 표현에 강하게 집중 | 같은 조건에서도 출력 차이가 생길 수 있음 |
| `0.2` | 비교적 일관되고 보수적인 표현 | 같은 의미를 나타내는 표현의 폭이 좁아질 수 있음 |
| `0.3` | 일관성 중심의 요약 | 커밋과 PR의 사실 중심 요약과 형식 일관성을 위한 기본값 |
| `0.7` | 표현 다양성 증가 가능 | 불필요한 표현 차이와 근거에서 벗어난 요약을 확인할 필요 |

프로젝트는 실제 변경의 정확한 요약과 일관된 커밋·PR 형식을 우선한다. `0.3`은 이 목적과 비교 가능한 평가 조건을 위한 설계 기본값이다. 사실 일치 여부는 Git diff를 기준으로 사람이 확인한다. [실험 상태](EXPERIMENT.md)

아래는 도움말 함수에 안내 문구 한 줄을 추가한 동일한 합성 Git diff를 가정한 **설명용 예시**다. 문구는 직접 작성했으며 실제 API 관측값은 미확보 상태다.

```diff
diff --git a/cli.py b/cli.py
--- a/cli.py
+++ b/cli.py
@@ -12,1 +12,2 @@
 def show_help():
+    print("사용 예시: app --help")
```

| 예시 온도 | 커밋 제목 예시 |
|---|---|
| `0.2` | 도움말에 사용 예시 추가 |
| `0.7` | CLI 도움말에 `app --help` 실행 예시 표시 |

`temperature`는 토큰 후보가 선택되는 방식에 영향을 준다. CLI `-max-tokens`는 `max_completion_tokens` 한도로 매핑되어, 화면에 보이는 생성 토큰과 모델이 사용하는 경우 추론 토큰을 포함한 생성 상한을 정한다. 온도를 높여도 짧은 결과가 나올 수 있다. 큰 상한에서도 모델은 일찍 출력을 마치거나 세부 정보를 적게 담을 수 있다. 컨텍스트 창은 시스템 지시·Git 데이터 등 입력과 생성에 쓰이는 전체 토큰 용량이다. 요청별 출력 상한은 그중 생성에 쓸 수 있는 예산이다. 안전 모드의 입력 경로·diff 문자 및 줄 수 제한도 별도로 적용한다. API가 `finish_reason=length`를 반환하면 초안을 출력하기 전에 오류 처리한다. [OpenAI 모델 한도](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Chat Completions 요청 명세](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)

## K04 재생성과 후처리 선택 근거

재생성은 형식이나 길이가 어긋난 출력에 맞춰 프롬프트를 고친 뒤 모델을 다시 호출하는 방식이다. 복잡한 구조를 재구성하거나 문장을 자연스럽게 다듬는 데 도움이 될 수 있다. 추가 요청만큼 시간과 비용이 들고, 새 문구나 사실이 달라질 수 있어 호출 횟수와 변경 내용의 검증이 필요하다. 후처리는 수신한 초안에서 공백과 표식을 정규화하고 길이, 헤더, 불릿 구조를 코드로 확인한다. 형식 통제와 경계값 시험이 쉽고 추가 모델 호출 비용을 피한다. 형식 검사가 통과해도 사실은 틀릴 수 있으며, 과도한 자동 편집이나 잘라내기는 의미를 바꿀 수 있다.

| 비교 항목 | 재생성 | 후처리 |
|---|---|---|
| API 호출 횟수 | 추가 호출 | 최초 요청만 사용 |
| 비용 | 추가 토큰 사용으로 늘어날 수 있음 | 형식 처리의 추가 모델 요금 없음 |
| 응답 시간 | 다음 API 응답까지 대기 | 로컬 규칙을 바로 적용 |
| 형식 제어 | 새 생성 결과에 좌우 | 검사 규칙에 따라 허용 또는 오류 |
| 의미 보존 | 다시 쓴 문장이 의미나 사실을 바꿀 수 있음 | 공백·표식 중심으로 다루고 문구를 보존 |
| 시험 가능성 | 모델 출력 변화와 호출 제한을 시험 | 고정 입력으로 길이와 구조의 경계를 시험 |

현재 흐름은 Git 변경 수집 → 키 확인 및 컨텍스트 보호 → 프롬프트 작성 → API 요청 1회 → 응답 마스킹 → 출력 정규화 및 길이·구조 검사 → 정상 출력 또는 오류 종료 → 사용자 검토다. 변경이 없으면 API 경로 진입 전에 종료한다. `format_draft()`는 줄바꿈·바깥 공백·외곽 코드 블록을 정리하고 PR 불릿 표식을 `- `로 통일한다. 커밋 제목이 51~72자이면 경고와 함께 출력하고, 커밋 72자 또는 PR 80자를 초과하면 오류 처리한다. PR의 필수 헤더나 불릿이 빠지거나 터미널 제어문자가 검출되면 초안을 내보내기 전에 `DraftError`로 종료한다. 이때 규칙 위반의 원인을 알리고 제목 및 내용의 수정은 사용자에게 맡긴다. 사용자는 정상 출력된 초안도 실제 변경 내용, 변경 이유, 시험 결과와 대조한다.

이 선택은 실행당 모델 요청을 1회로 제한하고, 형식 기준을 일관되게 적용하면서 변경 사실의 최종 판단을 사용자에게 맡기기 위한 것이다. T10·T12~T14는 제목 길이와 PR 헤더·불릿 경계를, T19는 실패 시 재시도 없는 1회 요청과 로그를, T20은 실제 Git과 HTTP Mock을 연결한 흐름을 검증했다. [기존 시험 결과](TEST_REPORT.md) · [시험 구현](../tests/test_assistant.py)

기준 커밋은 문서에 기록하고 작업 트리의 변경 파일과 검증 결과를 진행 원장에서 추적한다. 실행 도구는 기존 Codex, GitHub MCP, `unittest`를 사용한다. 공식 문서에 있는 결과 예시는 형식 참고로 사용하고 실행 증거는 합성 저장소에서 별도로 얻는다.
