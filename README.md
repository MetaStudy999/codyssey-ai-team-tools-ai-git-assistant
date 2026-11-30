# B3-2 AI Git Assistant — 공식 평가 항목별 입문자 가이드

코드를 고친 뒤 무엇을 왜 바꾸었는지 설명하는 커밋 메시지(Commit Message)와 풀 리퀘스트(Pull Request, PR) 초안을 만드는 Python 도구입니다. Git의 변경 내용을 수집하고 OpenAI REST API로 초안을 생성한 다음, 길이와 형식을 검사하여 터미널에 출력합니다. 실제 커밋과 PR 게시 여부는 사람이 결정합니다.

**읽는 순서:** 아래의 실습 준비를 한 번 진행한 뒤, 평가 항목 #01~#18을 순서대로 따라 하세요. 각 항목은 평가 질문 → 입문자용 답변 → 실습 또는 코드 근거로 구성했습니다. [미션 수행 기준](docs/MISSION.md) · [공식 평가 기준](docs/EVALUATION.md) · [요구사항 추적표(RTM)](docs/TRACEABILITY.md)

> 공식 평가 기준은 4개 영역 18항목입니다. 별도 AI 사전평가의 16개 항목과 구분합니다. 로컬 Git과 HTTP 모의 응답(Mock)으로 검증한 결과를 실제 모델 호출이나 공식 평가 합격으로 표시하지 않습니다.

## 평가자 앞에서 설명하는 방법

**발표 첫 문장:** 안녕하세요. 저는 B3-2 AI Git Assistant를 개발했습니다. 이 프로젝트는 코드 변경 내용을 바탕으로 커밋 메시지와 PR 초안을 만들고, 안전성과 출력 형식을 검증하여 사람이 검토할 수 있도록 돕는 도구입니다. 지금부터 공식 평가의 순서대로 기능, 구현 구조, 핵심 개념, 문제 해결 방법을 설명하겠습니다.

| 설명 순서 | 평가 항목 | 기억할 핵심 |
|---|---|---|
| 1. 무엇을 하는가? | #01~#07 | 생성 · 예외 · 형식 검증 |
| 2. 어떻게 만들었는가? | #08~#11 | 모듈 분리 · CLI 옵션 · 오류 처리 |
| 3. 왜 그렇게 설계했는가? | #12~#15 | 온도 · 토큰 · 프롬프트 · 후처리 |
| 4. 안전하게 활용하려면? | #16~#18 | 사람 검토 · 민감정보 · 개선 방향 |

각 항목의 **답변** 문단은 평가자에게 그대로 읽으면서 설명할 수 있도록 작성했습니다. 도식은 화살표 순서대로 설명하고, 평가자가 추가 질문하거나 실제 기능 확인을 요청하면 아래의 실습 명령·코드·시험 근거를 보여 주세요. 실행하지 않은 실제 API 실험과 공식 평가 결과는 완료로 설명하지 않습니다.

## 0. 실습 준비 (평가 항목 아님)

### 0.1 설치 및 실행

Python 3.10 이상, Git, Bash 터미널이 필요합니다. 프로그램과 시험에는 Python 표준 라이브러리를 사용합니다. 아직 저장소가 없으면 복제합니다. 이미 받아 두었다면 기존 폴더를 열고 두 번째 명령 블록부터 실행하세요.

~~~bash
git clone https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-git-assistant.git
cd codyssey-ai-team-tools-ai-git-assistant
~~~

~~~bash
python3 --version
git --version
python3 -m venv --without-pip .venv
B32_SRC="$PWD"
B32_PY="$B32_SRC/.venv/bin/python"
"$B32_PY" "$B32_SRC/main.py" --help
~~~

가상환경(venv)은 프로젝트에서 사용할 독립적인 Python 환경입니다. 도움말에 `commit`과 `pr`이 보이면 준비되었습니다. 아래 명령들은 같은 터미널에서 순서대로 실행합니다.

### 0.2 안전한 실습용 Git 저장소 만들기

Git은 파일 변경 이력을 관리하는 도구입니다. 커밋(Commit)은 파일의 특정 상태를 이력으로 저장하는 일입니다. diff는 이전과 이후의 차이, 스테이징(Staging)은 다음 커밋에 넣을 변경을 지정하는 과정입니다.

기존 프로젝트를 수정하지 않도록 임시 폴더 두 개를 만듭니다. 하나는 변경이 있는 실습용, 다른 하나는 F04에서 사용할 변경 없는 실습용입니다.

~~~bash
B32_LAB=$(mktemp -d)
cd "$B32_LAB"
git init -q --template=
printf '%s\n' '기존 안내' > notice.txt
git add -- notice.txt
git -c user.name='B3-2 Lab' -c user.email=lab@example.test \
  -c commit.gpgSign=false -c core.hooksPath=/dev/null commit -qm 'docs: 실습용 안내 추가'

B32_CLEAN=$(mktemp -d)
git clone -q --local --template= "$B32_LAB" "$B32_CLEAN"

printf '%s\n' '새 안내' > notice.txt
git status --short
git --no-pager diff
git add -- notice.txt
git status --short
git --no-pager diff --cached
~~~

`git status`는 변경 파일의 상태를 보여 주고, `git diff`는 스테이징하지 않은 변경 내용을, `git diff --cached`는 스테이징한 변경 내용을 보여 줍니다. 실습에는 가상의 안내 문구만 사용합니다.

### 0.3 비용 없는 시험과 실제 AI 실행의 차이

HTTP Mock은 시험에서 미리 준비한 응답을 반환하는 모의 API입니다. API Key 없이 기능과 오류 처리, 출력 형식을 시험할 수 있습니다.

~~~bash
(
  cd "$B32_SRC" &&
    PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -v
)
~~~

기존 내부 시험 T01~T20은 통과 기록이 있습니다. [시험 보고서](docs/TEST_REPORT.md) · [실행 로그](evidence/logs/p08-unittest.txt). 실제 API 호출과 파라미터 효과 실험은 별개입니다.

**실제 API 실습은 승인된 프로젝트 키, 모델 접근 권한, 사용량 및 비용 한도를 확인한 경우에만 실행합니다.** ChatGPT 구독과 별도 API 과금은 동일하지 않습니다. 키가 없다면 Mock 시험을 먼저 따라 하세요.

Bash에서 키를 직접 입력해 화면과 명령 기록에 값이 남지 않게 합니다. 실제 키를 문서, 채팅, 소스, Git 커밋에 넣지 마세요.

~~~bash
read -rsp 'OpenAI API 키: ' OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
~~~

환경변수(Environment Variable)는 프로그램에 설정을 전달하는 값입니다. `AI_API_KEY`도 지원하며 두 변수 중 `OPENAI_API_KEY`가 우선입니다. 이미 승인된 키가 설정되어 있으면 위 입력을 건너뜁니다.

## 1. 기능 동작 검증 (7항목)

**이어서 설명할 문장:** 먼저 이 프로그램이 실제로 어떤 일을 하며, 입력이 없거나 잘못된 경우 어떻게 대응하는지 설명하겠습니다.

### 평가 #01 · F01 — 커밋 메시지 자동 생성

**평가 항목:** 프로젝트 루트에서 커밋 메시지 생성 명령을 실행하면 커밋 메시지가 터미널에 출력되는가?

**답변:** 저는 코드를 수정할 때 작성해야 하는 커밋 메시지를 AI가 초안으로 만들어 주는 도구를 개발했습니다. Git으로 변경 내용을 읽고 AI API에 전달한 다음, 제목이 한 줄인지 확인하여 터미널에 출력합니다. 기존 모의 시험에서는 이 흐름을 확인했으며, 실제 모델 호출은 별도의 API 검증이 필요합니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["Git 변경사항"] --> B["AI에 요약 요청"]
    B --> C["한 줄 제목 검사"]
    C --> D["터미널 초안 출력"]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class B,C process
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class D success
~~~

실제 API 실습:

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" commit -safe-mode
~~~

출력 형식 예시(설명용 또는 Mock):

~~~text
--- Commit Message ---
docs: 안내 문구 갱신
~~~

`docs:`는 문서 관련 변경이라는 접두사입니다. 헤더 아래 제목만 복사하고 실제 스테이징된 변경과 일치하는지 확인한 후 커밋에 사용합니다. 프로그램 자체는 자동 커밋이나 push를 하지 않습니다.

**코드·검증 근거:** [main.py](main.py), [출력 모듈](git_assistant/output.py), T09·T20. 로컬 Git+HTTP Mock 검증 완료, 실제 모델 응답 검증은 대기입니다.

### 평가 #02 · F02 — PR 제목 및 본문 자동 생성

**평가 항목:** PR 생성 명령을 실행하면 PR 제목과 본문 초안이 터미널에 출력되는가?

**답변:** PR은 제가 바꾼 코드를 팀원이 검토하도록 요청하는 절차입니다. 이 프로그램의 pr 명령은 변경 내용을 요약하여 PR 제목과 본문을 각각 출력합니다. 사용자는 두 내용을 GitHub에 복사하기 전에 검토하며, 프로그램은 PR을 자동 등록하지 않습니다.

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" pr -safe-mode
~~~

출력 형식 예시(설명용 또는 Mock):

~~~text
--- PR Title ---
docs: 안내 문구 갱신

--- PR Body ---
## Why
- 안내 문구를 명확하게 전달하기 위해

## What
- notice.txt의 기존 안내 문구를 새 안내로 수정

## How to Test
- cat notice.txt로 새 안내 문구가 출력되는지 확인
~~~

제목과 본문을 GitHub PR의 해당 입력 칸에 각각 복사할 수 있습니다. PR은 사용자가 직접 확인하고 작성합니다. 프로그램이 읽는 것은 현재 작업 트리의 변경이며 브랜치 전체 커밋을 자동으로 분석하지 않습니다.

**코드·검증 근거:** [출력 모듈](git_assistant/output.py), T11·T20. Mock 시험 완료, 실제 모델 호출은 대기입니다.

### 평가 #03 · F03 — API Key 미설정 오류 처리

**평가 항목:** API Key가 설정되지 않은 상태에서 실행하면 오류 메시지를 표시하고 종료하는가?

**답변:** API Key는 AI 서비스에 접근할 권한을 증명하는 인증값입니다. 변경 내용이 있어도 키가 없다면 외부 서버에 요청하지 않고 환경변수 설정 안내를 출력합니다. 오류를 뜻하는 종료 코드 1을 반환하며, 키는 소스 코드에 직접 넣지 않습니다.

~~~bash
cd "$B32_LAB"
if env -u OPENAI_API_KEY -u AI_API_KEY "$B32_PY" "$B32_SRC/main.py" commit; then
  printf '종료 코드 0\n'
else
  printf '종료 코드 %s\n' "$?"
fi
~~~

예상 결과:

~~~text
[ERROR] OPENAI_API_KEY 또는 AI_API_KEY 환경변수를 설정하세요.
종료 코드 1
~~~

`env -u`는 이 명령에서만 키 환경변수를 제외하므로 기존 터미널의 키는 변경하지 않습니다.

**코드·검증 근거:** [main.py](main.py), T06. 키 누락 오류와 API 미호출 확인.

### 평가 #04 · F04 — 변경사항이 없는 경우

**평가 항목:** Git 변경사항이 없을 때 변경 사항이 없다는 안내를 표시하는가?

**답변:** Git에서 변경된 내용이 없다면 AI가 요약할 내용도 없습니다. 그래서 API를 호출하지 않고 변경 사항이 없다는 메시지를 출력한 뒤 정상 종료 코드 0을 반환합니다. 불필요한 요청과 비용을 줄이기 위한 설계입니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["Git 변경 확인"] --> B{"변경이 있는가?"}
    B -->|없음| C["안내 후 종료 0"]
    B -->|있음| D{"API Key가 있는가?"}
    D -->|없음| E["오류 안내 후 종료 1"]
    D -->|있음| F["AI 요청 1회 시도"]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F
    class B,D warning
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class C success
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F
    class E warning
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class F process
~~~

~~~bash
(
  cd "$B32_CLEAN" &&
  git status --short &&
  env -u OPENAI_API_KEY -u AI_API_KEY "$B32_PY" "$B32_SRC/main.py" commit
)
printf '종료 코드 %s\n' "$?"
~~~

예상 결과:

~~~text
변경 사항이 없습니다.
종료 코드 0
~~~

**코드·검증 근거:** [main.py](main.py), [Git 수집 코드](git_assistant/git_context.py), T05. 변경 없는 임시 저장소에서 확인.

### 평가 #05 · F05 — PR의 Why / What / How to Test

**평가 항목:** PR 본문에 Why, What, How to Test 구조가 있고 각 섹션에 최소 1개 불릿이 포함되는가?

**답변:** PR 본문은 왜 바꿨는지(Why), 무엇을 바꿨는지(What), 어떻게 확인하는지(How to Test)로 나눴습니다. 각 부분에 설명이 한 개 이상 있도록 불릿(Bullet) 목록을 검사합니다. 평가자는 변경 목적과 내용, 확인 방법을 한눈에 구분할 수 있습니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["PR 본문"] --> B["Why · 변경 이유"]
    A --> C["What · 변경 내용"]
    A --> D["How to Test · 확인 방법"]
    B --> E["각 섹션에 불릿 1개 이상"]
    C --> E
    D --> E
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class B,C,D process
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class E success
~~~

| 섹션 | 의미 | 안내 문구 실습 예시 |
|---|---|---|
| Why | 왜 바꾸었는가? | 안내 문구를 더 명확하게 전달하기 위해 |
| What | 무엇을 바꾸었는가? | notice.txt의 문구 수정 |
| How to Test | 어떻게 확인하는가? | cat notice.txt로 출력 확인 |

`format_draft()`는 세 헤더의 순서와 각 섹션의 비어 있지 않은 불릿을 검사합니다. 하나라도 없으면 형식 오류를 반환합니다. How to Test는 실행할 방법의 제안이며, 실제 시험을 했다는 의미는 아닙니다.

**코드·검증 근거:** [output.py](git_assistant/output.py), T11·T13·T14.

### 평가 #06 · F06 — 파라미터 변경 효과 비교

**평가 항목:** `-temperature` 또는 `-max-tokens` 값을 변경해 실행했을 때 출력 길이나 상세도 차이를 재현할 수 있는가?

**답변:** 같은 Git 변경에 모델과 프롬프트는 그대로 두고 생성 옵션 하나만 바꿉니다. 예를 들어 최대 생성 토큰을 100에서 500으로 바꿔 본문의 길이와 잘림 여부를 비교합니다. 현재 옵션이 API 요청에 전달되는 것은 모의 시험에서 확인했고, 실제 출력 차이는 승인된 API 실험으로 확인해야 합니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["동일 Git diff · 모델 · 프롬프트 · 온도"] --> B["토큰 상한 100"]
    A --> C["토큰 상한 500"]
    B --> D["길이 · 상세도 · 잘림 비교"]
    C --> D
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class B,C process
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class D success
~~~

승인된 실제 API 실험 예시(각 명령은 별도 API 요청을 시도함):

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" pr -model gpt-5.4-mini -temperature 0.3 -max-tokens 100 -safe-mode
"$B32_PY" "$B32_SRC/main.py" pr -model gpt-5.4-mini -temperature 0.3 -max-tokens 500 -safe-mode
~~~

같은 Git 상태·diff, 모델, 프롬프트, 안전 모드, 온도를 유지하고 출력 상한만 변경합니다. 승인된 추가 예산이 있다면 반대로 상한 300을 고정하고 온도를 0.0, 0.3, 0.7로 비교합니다.

| 기록 항목 | 비교할 내용 |
|---|---|
| 성공 여부 | 정상 출력인지 오류인지 |
| 출력 길이 | 제목·본문 길이 |
| 상세도 | 불릿 수와 설명 내용 |
| 형식 | 세 필수 섹션과 제목 제한 준수 |
| 사실 일치 | 실제 diff와 일치하는지 |

상한을 높이면 완결된 출력을 만들 여유가 생길 수 있지만 반드시 더 긴 결과가 나오지는 않습니다. 차이가 작거나 없다면 그대로 기록합니다. 키 없이 T15·T16·T17로 요청값 전달은 확인할 수 있습니다.

**코드·검증 근거:** [API 코드](git_assistant/api.py), [실험 설계 EXP01~06](docs/EXPERIMENT.md). 현재 Mock의 파라미터 매핑 확인만 완료이며 실제 생성 효과는 미관측입니다.

### 평가 #07 · F07 — 제목 길이 및 출력 형식 검증

**평가 항목:** 커밋 및 PR 출력이 정해진 길이와 형식 규칙을 만족하는가?

**답변:** AI가 작성한 문장이 규칙에 맞는지 프로그램이 다시 검사합니다. 커밋 제목은 50자 이내를 권장하고 최대 72자, PR 제목은 최대 80자로 제한합니다. 필수 헤더나 불릿이 없거나 최대 길이를 넘으면 오류를 알리고 정상 초안으로 내보내지 않습니다.

| 항목 | 기준 |
|---|---|
| 커밋 제목 | 50자 이내 권장, 51~72자는 경고 후 허용, 73자 이상 오류 |
| PR 제목 | 최대 80자, 한 줄 |
| PR 본문 | Why / What / How to Test 순서, 각 최소 1개 내용 있는 불릿 |
| 팀 규약 | 접두사도 제목 길이에 포함 |

길이 초과나 필수 구조 누락은 잘못된 결과를 그대로 내보내지 않고 오류 처리합니다. 사용자는 실제 변경에 맞는 짧은 표현을 다시 검토합니다.

**코드·검증 근거:** [output.py](git_assistant/output.py), T10·T12~T14.

## 2. 구현 구조 설명 (4항목)

**이어서 설명할 문장:** 지금까지 기능을 설명했습니다. 다음은 이런 기능을 어떤 모듈로 나누었고, 왜 그렇게 설계했는지 말씀드리겠습니다.

<a name="git-수집과-ai-api-호출을-분리한-이유-s01"></a>

### 평가 #08 · S01 — Git 수집과 AI API 호출을 분리한 이유

**평가 항목:** Git 변경사항 수집 로직과 AI API 호출 로직을 왜 분리했는지 설명할 수 있는가?

**답변:** Git 수집은 내 컴퓨터에서 변경된 파일을 읽는 일이고, AI API 호출은 외부 서버와 통신하는 일입니다. 두 역할을 분리하면 Git 부분은 인터넷 없이 시험하고, API 부분은 모의 응답(Mock)으로 오류까지 시험할 수 있어 수정과 유지보수가 쉬워집니다. 이것이 관심사 분리(Separation of Concerns, SoC)와 단일 책임 원칙(Single Responsibility Principle, SRP)입니다. 두 부분을 연결하는 데이터 형식은 통합 시험으로 확인합니다.

| 파일·함수 | 담당 역할 |
|---|---|
| [git_context.py](git_assistant/git_context.py) · collect_changes() | Git 상태, 경로, staged/unstaged diff 수집 |
| [security.py](git_assistant/security.py) · prepare_context() | 민감정보 보호 및 전송 데이터 구성 |
| [prompts.py](git_assistant/prompts.py) · build_messages() | AI 지시와 Git 데이터 구성 |
| [api.py](git_assistant/api.py) · generate() | 인증, HTTPS 요청, 모델 옵션, 응답과 오류 처리 |
| [output.py](git_assistant/output.py) · format_draft() | 제목·본문의 형식 검증 |
| [main.py](main.py) · main() | CLI 및 전체 흐름 연결 |

~~~mermaid
flowchart TD
    G["Git 상태 및 diff 수집"] --> S["안전 모드 및 컨텍스트 구성"]
    S --> P["프롬프트 생성"]
    P --> A["AI REST API 호출"]
    A --> O["출력 검증"]
    O --> U["터미널 출력 및 사람 검토"]
~~~

분리하면 Git 변경 수집만 네트워크 없이 시험할 수 있고, API는 Mock으로 교체해 인증 실패와 네트워크 오류를 시험할 수 있습니다. 한쪽을 수정할 때 다른 쪽에 미치는 영향을 줄여 유지보수하기 쉽습니다(낮은 결합도, 높은 응집도). 반면 모듈 사이에 전달하는 데이터와 인터페이스를 관리해야 하므로 통합 시험도 필요합니다.

**코드·검증 근거:** [상세 설계 S01](docs/DESIGN.md#s01-git-수집과-ai-api-호출-분리), T03·T04·T20. 기존 T20은 실제 임시 Git과 HTTP Mock을 연결하여 시험했습니다.

### 평가 #09 · S02 — 프롬프트와 출력 포맷팅의 책임 분리

**평가 항목:** 프롬프트 구성과 출력 포맷팅(길이 규칙 포함)을 어떻게 분리했고 그 이유는 무엇인가?

**답변:** 프롬프트(Prompt)는 AI에게 어떤 글을 작성할지 알려 주는 지시문입니다. 출력 포맷팅(Formatting)은 AI가 작성한 글을 받은 뒤 길이와 구조를 정리하고 검사하는 역할입니다. 과제 양식을 안내하는 것과 제출물을 검사하는 것을 나누듯, 두 모듈을 분리하여 각각 개선하고 시험할 수 있도록 했습니다.

- `build_messages()`: 커밋/PR 작성 규칙과 JSON Git 데이터를 구성합니다.
- `format_draft()`: 공백과 바깥 코드 블록을 정리하고 제목 길이, 헤더, 불릿을 확인합니다.

입문자 예로, 선생님이 과제 양식을 안내하는 것이 프롬프트이고, 제출된 과제가 양식에 맞는지 확인하는 것이 출력 검증입니다. AI에 규칙을 알려 주는 것만으로는 규칙 준수가 보장되지 않습니다. 분리하면 프롬프트 개선과 출력 규칙 시험을 독립적으로 할 수 있고 과도한 자동 수정을 방지합니다.

**코드·검증 근거:** [prompts.py](git_assistant/prompts.py), [output.py](git_assistant/output.py), T13·T14·T18.

<a name="파라미터를-cli-옵션으로-제공한-이유-s03"></a>

### 평가 #10 · S03 — API 파라미터를 CLI 옵션으로 설계한 이유

**평가 항목:** API 파라미터를 CLI 옵션으로 설계한 이유를 재현성과 실험 편의성 관점에서 설명할 수 있는가?

**답변:** CLI 옵션은 명령줄에서 프로그램의 설정을 바꾸는 기능입니다. 모델, 생성 온도, 최대 토큰을 옵션으로 제공하면 소스 코드를 수정하지 않고 같은 변경 내용에서 조건만 바꿔 실험할 수 있습니다. 실행 명령을 기록하면 다른 사람도 같은 조건을 재현할 수 있고, 사용량과 비용도 조절할 수 있습니다. 다만 동일 조건에서 항상 같은 AI 문장이 나온다는 뜻은 아닙니다.

| 옵션 | 기본값 | 제공 이유 |
|---|---|---|
| -model | gpt-5.4-mini | 목적과 지원 기능에 맞는 모델 선택 |
| -temperature | 0.3 | 일관성과 표현 다양성 비교(입력 허용 0~2) |
| -max-tokens | 300 | 생성 상한, 잘림 및 비용 관리(양의 정수) |
| -safe-mode | 끔 | 민감정보 보호와 전송 범위 제한 |
| --convention-scope | 미설정 | 선택적 팀 제목 규약 적용 |

예를 들어 F06처럼 한 명령에서 온도만 변경하고 나머지를 고정합니다. 재현되는 것은 실행 조건이며 동일 문장까지 보장하는 것은 아닙니다. 모델별 지원 파라미터 및 권한은 실제 호출 전에 확인합니다.

**코드·검증 근거:** [main.py](main.py), [api.py](git_assistant/api.py), [상세 설계 S03](docs/DESIGN.md#s03-api-파라미터를-cli-옵션으로-제공한-이유), T01·T15~T17.

### 평가 #11 · S04 — 오류 처리 방식과 선택 이유

**평가 항목:** API Key 누락, 네트워크 오류 등 오류를 어떻게 처리했고 왜 그렇게 설계했는가?

**답변:** 오류가 발생하면 프로그램은 문제가 생긴 이유를 알려 주고 잘못된 초안을 정상 결과로 출력하지 않습니다. 정상 출력과 오류 출력을 분리하고, 종료 코드 0은 정상 종료, 1은 실행 오류, 2는 명령 입력 오류로 구분합니다. 또한 자동 재호출을 하지 않아 불필요한 반복 요청과 비용을 막습니다.

| 상황 | 종료 코드 | 해결 방법 |
|---|---:|---|
| 변경 없음 | 0 | 예상과 다르면 git status 확인 |
| 키 누락 | 1 | 현재 터미널의 환경변수 확인 |
| Git 경로 오류 | 1 | git rev-parse --show-toplevel 확인 |
| HTTP 401·403 | 1 | 키와 프로젝트·모델 접근 권한 확인 |
| HTTP 400·404 | 1 | 모델명 및 옵션 지원 확인 |
| 네트워크·시간 초과 | 1 | HTTPS 연결, 프록시 확인(타임아웃 30초) |
| HTTP 429 | 1 | 사용량 및 호출 속도 한도 확인 |
| 토큰 한도 잘림 | 1 | 부분 초안 폐기, 상한과 입력 범위 확인 |
| 출력 형식 위반 | 1 | 제목·필수 섹션 검토 후 수정 |
| CLI 옵션 오류 | 2 | commit --help 또는 pr --help 확인 |

오류 메시지에 키나 원본 HTTP 오류 본문을 노출하지 않습니다. 사용자에게 원인과 해결 방향을 알려 주는 것이 예외 처리(Exception Handling)의 목적입니다.

**코드·검증 근거:** [main.py](main.py), [API 오류 처리](git_assistant/api.py), [보안 문서](docs/SECURITY.md), T06~T08·T19.

## 3. 핵심 개념 이해 (4항목)

**이어서 설명할 문장:** 다음은 AI가 초안을 생성하는 데 필요한 온도, 토큰, 프롬프트와 출력 검증의 의미를 설명하겠습니다.

<a name="생성-온도와-토큰-예산-k01k02"></a>

### 평가 #12 · K01 — temperature의 영향

**평가 항목:** AI API 요청 시 temperature를 높이거나 낮추면 결과가 어떻게 달라지는가?

**답변:** 생성 온도(Temperature)는 AI가 다음 토큰을 고르는 확률에 영향을 주는 설정입니다. 토큰은 AI가 글을 읽고 만드는 작은 단위입니다. 온도가 낮으면 상대적으로 가능성이 높은 표현을, 높으면 더 다양한 표현을 선택할 수 있습니다. 이 프로젝트는 창의성보다 변경 사실과 표현의 일관성이 중요하여 0.3을 기본값으로 선택했습니다. 낮은 온도도 정확성을 보장하지는 않습니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["같은 변경 내용으로 다음 표현 선택"] --> B["낮은 온도"]
    A --> C["높은 온도"]
    B --> D["확률이 높은 표현에 상대적으로 집중"]
    C --> E["다른 표현을 선택할 가능성 증가"]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class B,D success
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class C,E process
~~~

> 도식은 일반적인 개념 설명입니다. 실제 출력 분포나 모델 실험 결과를 나타낸 것은 아닙니다.

| 온도 예시 | 일반적인 기대 효과 |
|---:|---|
| 0.0 | 상대적으로 일관된 표현 |
| 0.2 | 보수적인 요약 |
| 0.3 | 이 도구의 일관성 중심 기본값 |
| 0.7 | 표현의 다양성 증가 가능 |

예를 들어 동일한 안내 문구 수정에 대해 `안내 문구 수정` 또는 `상태 안내 문장을 더 명확하게 갱신` 같은 표현을 생각해 볼 수 있습니다. 이는 **설명용 예시이며 실제 모델 관측값이 아닙니다.**

커밋과 PR은 창의적인 글쓰기보다 사실 중심의 요약과 일정한 형식이 중요하므로 0.3을 기본값으로 선택했습니다. 낮은 온도에서도 사실 오류나 결과 차이가 발생할 수 있고, 높은 온도가 항상 더 창의적이거나 정확하다는 뜻은 아닙니다.

**근거:** [상세 설계 K01](docs/DESIGN.md#k01-temperature의-영향과-기본값), [실험 설계](docs/EXPERIMENT.md), F06.

### 평가 #13 · K02 — max_tokens의 영향 및 설정 기준

**평가 항목:** max_tokens 값이 결과물에 어떤 영향을 미치며 어떤 기준으로 설정했는가?

**답변:** 최대 생성 토큰(Max Tokens)은 AI가 한 응답을 만들 때 사용할 수 있는 최대 예산입니다. 너무 작으면 PR 본문의 끝이 잘릴 수 있고, 값을 높이면 작성할 여유가 생깁니다. 저는 기본값을 300으로 설정하고 필요에 따라 조절하도록 했습니다. 실제 출력 길이와 비용은 모델이 사용한 토큰에 따라 달라집니다.

이 도구의 CLI 기본값은 300입니다. `-max-tokens` 값을 REST 요청의 `max_completion_tokens`에 전달합니다. 이 필드는 모델에 따라 화면에 표시되는 토큰과 추론에 사용되는 토큰을 포함할 수 있습니다.

| 개념 | 차이 |
|---|---|
| temperature | 다음 토큰을 고르는 확률적 방식 |
| max_tokens | 생성에 허용하는 최대 예산 |
| 컨텍스트 창(Context Window) | 입력 지시와 Git 데이터, 생성에 쓰이는 전체 토큰 용량 |

입력 Git diff가 너무 크면 전송 범위를 줄여야 하고, 출력이 잘렸다면 필요한 범위에서 출력 예산을 조절합니다. API가 토큰 한도에 따른 잘림을 반환하면 불완전한 PR을 출력하지 않고 오류 처리합니다. 더 높은 상한이 반드시 더 자세한 출력이나 고정 비용을 의미하지는 않습니다.

**코드·검증 근거:** [api.py](git_assistant/api.py), [상세 설계](docs/DESIGN.md), T16 및 EXP04~06의 요청 매핑. 실제 생성 효과 비교는 대기입니다.

### 평가 #14 · K03 — 프롬프트에 포함한 정보와 이유

**평가 항목:** 커밋과 PR의 목적에 맞는 결과를 얻기 위해 프롬프트에 어떤 정보를 넣었고 왜 그렇게 구성했는가?

**답변:** 프롬프트에는 AI가 따라야 할 작성 규칙과 실제 Git 변경 데이터를 함께 넣되 서로 분리했습니다. 규칙에는 한국어, 제목 길이, PR 양식이 있고, 데이터에는 변경 파일과 스테이징된 변경 및 아직 스테이징하지 않은 변경이 있습니다. AI가 추측보다는 실제 변경 내용에 근거해 초안을 만들도록 하기 위한 설계입니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["System · 작성 규칙"] --> C["프롬프트 메시지"]
    B["User · Git 변경 데이터 JSON"] --> C
    C --> D["AI가 초안 생성"]
    D --> E["프로그램의 형식 검사"]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A,B input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class C,D process
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class E success
~~~

| 구성 요소 | 목적 |
|---|---|
| system 메시지 | 한국어, 한 줄 제목, 제목 길이, PR 세 섹션, 근거에 맞는 작성 규칙 |
| changes | 변경 상태(status), 경로(path), 이름 변경 시 이전 경로(original_path) |
| staged_diff | 다음 커밋에 포함하도록 스테이징한 변경 |
| unstaged_diff | 아직 스테이징하지 않은 변경 |
| context_limited | 전송 제한으로 일부 데이터가 생략되었는지 표시 |

JSON은 프로그램 간에 구조화한 데이터를 전달하는 표기 방식입니다. 미추적 파일은 이름만 수집합니다. Git 파일 안에 지시문처럼 보이는 문장이 있어도 명령이 아닌 데이터로 취급하도록 모델에 지시합니다. 다만 지시만으로 프롬프트 인젝션을 완전히 차단한다고 보장할 수는 없습니다. 변경 이유를 알 수 없다면 AI 추정을 사실처럼 사용하지 않고 사람이 확인합니다.

**코드·검증 근거:** [prompts.py](git_assistant/prompts.py), [security.py](git_assistant/security.py), T18.

<a name="재생성과-후처리-선택-k04"></a>

### 평가 #15 · K04 — 재생성과 후처리 중 선택한 방식

**평가 항목:** 길이·형식 규칙 위반을 재생성으로 해결할지 후처리로 해결할지 선택했다면 그 이유는 무엇인가?

**답변:** 저는 AI에 다시 요청하는 재생성(Regeneration)보다 받은 응답을 검사하는 후처리(Post-processing)를 선택했습니다. 후처리는 공백과 표식을 정리하고 길이와 구조를 규칙으로 검사하므로 추가 API 비용이 없고 시험하기 쉽습니다. 잘못된 형식은 오류로 알리며, 문장의 사실 여부는 사용자가 확인합니다. 한 번만 API에 요청하고 원래 변경 의미를 임의로 바꾸지 않으려는 선택입니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["AI API 요청 1회"] --> B["응답 정규화"]
    B --> C{"길이와 형식 통과?"}
    C -->|예| D["초안 출력 후 사람 검토"]
    C -->|아니요| E["오류 안내 후 종료 1"]
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class A input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class B process
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F
    class C,E warning
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class D success
~~~

| 비교 | 재생성(Regeneration) | 후처리(Post-processing) |
|---|---|---|
| 방법 | AI에 다시 요청 | 받은 결과를 로컬 코드로 정리·검증 |
| 장점 | 복잡한 구조나 표현을 다시 작성 가능 | 형식 제어·시험·비용 관리가 쉬움 |
| 단점 | 추가 요청 비용과 응답 시간, 의미 변경 가능 | 형식 검사만으로 사실 오류를 고칠 수 없음 |
| 본 프로젝트 | 자동 재호출 미사용 | 정규화 후 검증, 위반 시 종료 코드 1 |

실행 흐름은 Git 수집 → 민감정보 보호 → 프롬프트 → AI API 요청 1회 → 응답 보호 → 정규화 및 검사 → 출력 또는 오류 종료 → 사용자 검토입니다. 후처리의 정확성은 형식 검증의 정확성을 뜻하며, 내용이 사실인지 여부는 사용자가 Git diff와 대조해야 합니다.

**코드·검증 근거:** [output.py](git_assistant/output.py), [main.py](main.py), [상세 설계 K04](docs/DESIGN.md#k04-재생성과-후처리-선택-근거), T10·T12~T14·T19·T20.

## 4. 확장 사고 및 문제 해결 (3항목)

**이어서 설명할 문장:** 마지막으로 AI 결과를 실제 프로젝트에서 안전하고 정확하게 사용하기 위해 어떤 검토와 보호가 필요한지 설명하겠습니다.

### 평가 #16 · E01 — AI 초안을 사람이 검토해야 하는 이유

**평가 항목:** AI가 생성한 커밋 및 PR 텍스트를 바로 사용하지 않고 검토해야 하는 이유는 무엇인가?

**답변:** AI가 만들어 준 문장이 자연스러워도 실제로 바꾸지 않은 기능이나 알 수 없는 변경 이유가 포함될 수 있습니다. 이런 그럴듯하지만 근거 없는 생성을 환각(Hallucination)이라고 합니다. 따라서 초안을 실제 Git diff와 대조하고, 테스트 방법과 실제 시험 결과 및 민감정보를 확인한 뒤 사람이 직접 적용합니다.

검토 체크리스트:

- [ ] 실제 변경 파일과 코드 내용이 일치하는가?
- [ ] 바꾸지 않은 기능이나 근거 없는 변경 목적이 포함되지 않았는가?
- [ ] How to Test의 제안과 실제로 실행한 시험 결과를 구분했는가?
- [ ] 개인정보·API 키·기밀 내용과 부정확하거나 편향된 표현이 없는가?
- [ ] 커밋/PR 제목 길이 및 본문 구조가 맞는가?
- [ ] 실제 커밋에 넣을 staged diff 또는 실제 PR의 전체 비교 내용과 대조했는가?

실습에서는 `cat notice.txt`로 새 안내가 표시되는지 확인합니다. 커밋·push·PR 등록을 자동 수행하지 않으므로 사용자가 검토를 완료한 뒤 적용할 수 있습니다.

**근거:** [보안 및 사용자 검토](docs/SECURITY.md), T20의 로컬 HEAD·인덱스·원격 refs 미변경 검증.

### 평가 #17 · E02 — Git diff의 민감정보 유출과 방지

**평가 항목:** git diff에 API Key나 개인정보가 포함될 수 있는 상황과 이를 방지하기 위한 방안을 설명할 수 있는가?

**답변:** Git diff에는 API Key나 개인정보처럼 외부에 보내면 안 되는 값이 포함될 수 있습니다. 그래서 민감한 값은 마스킹(Masking)으로 가리고, 안전 모드(Safe Mode)에서는 AI에 보낼 변경 내용의 양도 제한합니다. 합성 데이터 시험에서 보호 기능을 확인했지만 모든 기밀이 탐지된다는 보장은 없으므로 전송 전에 사람이 직접 검토합니다.

**핵심 도식 — 평가자에게 이 흐름을 가리키며 설명하세요.**

~~~mermaid
flowchart TD
    A["Git diff · 민감정보 포함 가능"] --> B["사람이 전송 대상 확인"]
    B --> C["안전 모드 · 마스킹 및 범위 제한"]
    C --> D["허용된 데이터만 API로 전송"]
    D --> E["응답도 검토 후 적용"]
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F
    class A warning
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    class B input
    classDef process fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    class C,D process
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    class E success
~~~

이 도구는 두 모드에서 활성 API 키가 Git 데이터나 초안에 나타나면 가립니다. `-safe-mode`를 지정하면 이메일, 알려진 서비스 토큰, 비밀번호 대입문, 개인 키 블록 등을 추가로 마스킹합니다. 안전 모드에서 변경 목록은 최대 10행, 경로 하나와 패치 한 줄은 각 512자, staged 우선으로 두 diff 합계 10개 패치 구획·200줄·32,768자로 제한합니다.

~~~bash
(
  cd "$B32_SRC" &&
  PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -p test_assistant.py -k test_T18 -v
)
~~~

기존 B03 합성 데이터 시험에서는 안전 모드 OFF 403줄 → ON 200줄 및 세 종류 값 마스킹을 확인했습니다. 패턴에 없는 기밀이나 민감한 파일명까지 완전히 보호한다고 보장할 수는 없습니다. 전송 전에 Git 상태와 diff를 직접 확인하고 외부 전송이 금지된 데이터는 요청하지 않습니다. 실인증값을 사용한 ON/OFF 비교는 하지 않습니다.

**코드·검증 근거:** [security.py](git_assistant/security.py), [보안 정책](docs/SECURITY.md), T18, [B03 비교 로그](evidence/logs/p10-b03.txt).

### 평가 #18 · E03 — 실제 팀 도입 시 우선 개선할 기능

**평가 항목:** 실제 팀 프로젝트에 적용한다면 어떤 기능을 가장 먼저 개선하고 싶고 그 우선순위의 근거는 무엇인가?

**답변:** 실제 팀에 적용한다면 AI API에 데이터를 보내기 전에 민감정보를 최종 확인하는 기능을 먼저 개선하고 싶습니다. 외부로 전달된 기밀은 회수하기 어렵기 때문입니다. 이후 팀의 제목 작성 규약과 AI 초안의 정확성 검토를 보강하겠습니다. 이는 현재 미션에서 이미 구현했다고 주장하는 기능이 아니라, 팀의 위험과 검토 비용을 고려한 개선 제안입니다.

| 팀의 문제 | 개선 후보 | 우선순위 근거 |
|---|---|---|
| 기밀정보 처리 | 전송 전 확인 및 파일 제외 정책 | 유출 위험 감소 |
| 제목 규약 불일치 | 팀별 템플릿 및 컨벤션 | 리뷰 시간과 작성 오류 감소 |
| 잘못된 AI 요약 | 변경 근거 표시 및 검토 절차 | 정확성과 신뢰성 향상 |

이 내용은 향후 개선 아이디어이며 새 기능을 이번 미션에 구현했다는 뜻이 아닙니다. 기존 B02 팀 규약과 B03 안전 모드의 검증 결과를 설명 근거로 활용합니다.

**근거:** [제7부 보너스 기준](docs/master-plan/PART_07_BONUS.md), [B02 비교 로그](evidence/logs/p10-b02.txt), [B03 비교 로그](evidence/logs/p10-b03.txt).

## 5. 공식 선택 보너스 과제 (필수 평가 18개와 별도)

**핵심 평가 마무리:** 이 도구는 변경 수집, AI 생성, 출력 검증을 분리하여 관리합니다. 특히 초안만 제공하고 실제 적용은 사람이 결정합니다. 필수 평가 18개에 대한 설명은 여기까지이며, 선택 보너스 과제는 별도로 증빙하겠습니다.

### B01 — 이전 미션 저장소에 실제 PR 적용

승인된 이전 미션 저장소의 작업 브랜치에서 의미 있는 변경을 수행합니다. 해당 저장소 루트에서 변경 내용을 검토한 후 승인된 키와 예산으로 다음 명령을 각각 한 번 실행합니다.

~~~bash
"$B32_PY" "$B32_SRC/main.py" commit -safe-mode
"$B32_PY" "$B32_SRC/main.py" pr -safe-mode
~~~

사용자가 초안을 수정하여 커밋 및 PR을 직접 작성합니다. 실제 PR 링크 1개, AI 초안과 최종 PR, 변경 이유 5~10줄을 남깁니다. 현재 실제 PR 증빙은 대기 상태입니다. [실습 LAB18](learning/LAB_GUIDE.md#lab18-github-제출과-실제-pr)

### 팀 컨벤션

**B02 — 커밋/PR 템플릿 사용자 정의.** 팀 컨벤션(Team Convention)은 팀에서 합의한 작성 규칙입니다. 이전 저장소의 제목을 참고하여 소문자 범위와 feat/fix/docs 유형을 선택했습니다. `--convention-scope b3-2`를 사용하면 `docs(b3-2): ...`와 같은 형식을 요구합니다. 범위는 소문자 영문·숫자와 내부 단일 하이픈을 사용하며 최대 32자입니다. 접두사도 길이에 포함됩니다.

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" commit --convention-scope b3-2 -safe-mode
~~~

실제 호출은 승인된 경우에만 실행합니다. 기존 합성 Mock 결과는 규약 적용 전후 비교를 보여 줍니다. [이전 저장소 사례](https://github.com/MetaStudy999/codyssey-basic-ai-git-assistant/commit/24f3236c325da0c0f0ab5c9985aed5fcdb78bfa8) · [B02 비교 로그](evidence/logs/p10-b02.txt)

### B03 — 안전 모드 고도화

E02의 수치 기반 안전 정책과 합성 입력 ON/OFF 결과를 사용하여 보호 수준과 전송 제한을 설명합니다. 실제 민감정보를 안전 모드 OFF 상태에서 외부로 보내지 않습니다. [B03 비교 로그](evidence/logs/p10-b03.txt)

## 6. 평가와 제출 준비

| 미션 결과물 | 확인 내용 |
|---|---|
| 실제 AI API 실행 증빙 | 승인된 키로 F01/F02 및 F06을 실행하고 실제 출력·종료 코드·비교 결과 기록 |
| GitHub 저장소 | 평가자가 소스·커밋·브랜치 이력을 열람할 수 있는지 확인 |
| README | 설치·실행·키 설정·출력 예시와 안전한 사용 방법 재현 |

~~~bash
git -C "$B32_SRC" status --short
git -C "$B32_SRC" diff HEAD --check
git -C "$B32_SRC" log -5 --oneline
git -C "$B32_SRC" branch -av
~~~

이미 통과한 시험 증거는 소스가 바뀌지 않았다면 재사용합니다. 실행 결과, 학습자가 직접 설명한 내용, 평가자의 공식 판정을 구분하여 기록합니다. 이 README의 재구성은 기존 평가 점수 갱신이나 실제 API 시험을 의미하지 않습니다.

### 관련 학습·평가 자료

| 자료 | 위치 |
|---|---|
| 공식 미션·평가 요약 | [MISSION.md](docs/MISSION.md) · [EVALUATION.md](docs/EVALUATION.md) |
| 요구사항·시험·평가 연결 | [TRACEABILITY.md](docs/TRACEABILITY.md) · [평가 준비표](assessment/EVALUATION_CHECKLIST.md) |
| 설계·실험·시험 | [DESIGN.md](docs/DESIGN.md) · [EXPERIMENT.md](docs/EXPERIMENT.md) · [TEST_REPORT.md](docs/TEST_REPORT.md) |
| 이론·실습·코드 학습 | [이론 교재](learning/THEORY_BOOK.md) · [18개 실습](learning/LAB_GUIDE.md) · [코드 해설](learning/SOURCE_CODE_GUIDE.md) |
| 학습·발표 자료 | [학습 PPTX 100장](presentation/B3-2_LEARNING_100.pptx) · [발표 PPTX 20장](presentation/B3-2_EVALUATION_20.pptx) · [15분 대본](presentation/B3-2_PRESENTATION_15MIN.md) · [예상 Q&A](presentation/B3-2_EXPECTED_QA.md) |
| 평가 문제 | [170문항](assessment/QUESTION_BANK_170.md) · [정답·해설](assessment/ANSWERS.md) |
| 수행 결과 | [진행 원장](docs/PROGRESS.md) · [최종 보고서](docs/FINAL_REPORT.md) · [독립 검토](ai-team/INDEPENDENT_REVIEW.md) · [마스터플랜](docs/MASTER_PLAN.md) |
| 제출 자료 | [제출 점검표](submission/SUBMISSION_CHECKLIST.md) · [기존 제출 ZIP](submission/B3-2_SUBMISSION.zip) · [증빙 명세](evidence/manifest.json) |

공식 원본과 비공개 증빙은 지정 Google Drive 폴더에서 관리합니다. 기존 제출 ZIP 및 그 SHA-256 명세는 사전평가 보완 시점의 보존된 제출본입니다. 이번 README의 평가 순서 재구성은 해당 ZIP에 소급 적용되지 않았으므로, 최종 제출 전에 승인된 제출 버전을 확정하고 필요한 경우 ZIP 및 해시를 갱신합니다.
