# B3-2 AI Git Assistant 따라하기

코드를 고친 뒤 **무엇을 왜 바꿨는지** 설명하는 커밋 메시지와 풀 리퀘스트(PR) 초안을 만들어 봅니다. 이 도구는 Git이 기록한 변경 내용을 읽고 OpenAI API에 요청을 보내, 사람이 검토할 초안을 터미널에 보여 줍니다. PR은 내 브랜치의 변경을 다른 브랜치에 합치기 전에 검토를 요청하는 절차입니다.

아래 순서대로 명령을 실행하고 각 단계의 예상 결과를 확인하세요. **📋 평가**가 붙은 단계는 평가자가 기능을 확인하거나 학습자에게 설명을 요청하는 항목입니다. F·S·K·E 번호로 해당 항목을 찾을 수 있습니다. [미션 수행 기준](docs/MISSION.md) · [공식 평가 기준](docs/EVALUATION.md)

## 1. 실행 환경 준비하기

Python 3.10 이상, Git, Bash 터미널이 필요합니다. 명령은 같은 터미널에서 순서대로 실행하세요. 가상환경은 이 프로젝트에서 사용할 Python 환경이며, 실행과 시험에는 Python 표준 라이브러리만 필요합니다.

저장소가 없다면 복제하고 폴더로 이동하세요. 이미 받아 두었다면 그 폴더를 터미널에서 열고 다음 명령 묶음부터 실행하세요.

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

도움말에 `commit`과 `pr`이 보이면 준비가 끝났습니다. `B32_SRC`는 소스 폴더, `B32_PY`는 가상환경의 Python 경로입니다. 다음 단계에서 폴더를 옮겨도 이 두 경로로 도구를 실행할 수 있습니다.

## 2. 실습용 저장소에서 Git 변경 확인하기

기존 작업과 섞이지 않도록 임시 저장소에서 안내 문구 한 줄을 바꿉니다. Git의 **커밋**은 파일의 특정 상태를 이력에 저장하는 일입니다. 먼저 기준 문구를 커밋해 두면 Git이 이후 수정 내용을 비교할 수 있습니다.

~~~bash
B32_LAB=$(mktemp -d)
cd "$B32_LAB"
git init -q --template=
printf '%s\n' '기존 안내' > notice.txt
git add -- notice.txt
git -c user.name='B3-2 Lab' -c user.email=lab@example.test \
  -c commit.gpgSign=false -c core.hooksPath=/dev/null commit -qm 'docs: 실습용 안내 추가'
~~~

### 📋 평가 F04 · 변경이 없는 경우 확인하기

~~~bash
git status --short
env -u OPENAI_API_KEY -u AI_API_KEY "$B32_PY" "$B32_SRC/main.py" commit
printf '종료 코드 %s\n' "$?"
~~~

`git status --short`는 빈 결과를 돌려줍니다. 도구는 `변경 사항이 없습니다.`를 출력하고 종료 코드 `0`을 반환합니다. 종료 코드는 명령의 결과를 숫자로 알려 줍니다. 이 경우 API 호출 없이 종료합니다.

### 안내 문구를 수정하고 스테이징하기

**diff**는 이전 내용과 현재 내용의 차이입니다. `git add`로 변경을 **스테이징**하면 다음 커밋에 넣을 내용으로 표시됩니다.

~~~mermaid
flowchart TD
    edit["notice.txt의 안내 문구 수정"]
    unstaged["git diff로 스테이징 전 변경 확인"]
    stage["git add로 다음 커밋에 넣을 변경 지정"]
    staged["git diff --cached로 스테이징한 변경 확인"]
    edit --> unstaged --> stage --> staged
~~~

~~~bash
printf '%s\n' '새 안내' > notice.txt
git status --short
git --no-pager diff
git add -- notice.txt
git status --short
git --no-pager diff --cached
~~~

diff의 `-기존 안내`는 지운 줄, `+새 안내`는 추가한 줄입니다. 상태 목록에서 `M`의 위치가 둘째 칸에서 첫째 칸으로 바뀌면 스테이징된 것입니다. 이 상태로 다음 단계를 진행하세요.

### 📋 평가 F03 · API 키가 없는 경우 확인하기

API 키는 프로그램이 API에 접근할 권한을 증명하는 값입니다. 아래 `env -u`는 이 명령을 실행하는 동안만 키 환경변수 두 개를 빼고 실행합니다.

~~~bash
if env -u OPENAI_API_KEY -u AI_API_KEY "$B32_PY" "$B32_SRC/main.py" commit; then
  printf '종료 코드 0\n'
else
  printf '종료 코드 %s\n' "$?"
fi
~~~

터미널에 `OPENAI_API_KEY 또는 AI_API_KEY 환경변수를 설정하세요.`라는 오류 안내가 나오고 종료 코드는 `1`입니다. 이번에도 API를 호출하기 전에 종료합니다.

## 3. 커밋 메시지와 PR 초안 만들기

### 📋 평가 E02 · API에 보낼 Git 변경 확인하기

키나 이메일이 파일 이름과 diff에 들어 있으면 요청에 실릴 수 있습니다. 실행 전에 `git status --short`, `git diff --cached`, `git diff`로 경로와 변경 내용을 확인하고, 외부에 보낼 수 없는 내용이 있으면 먼저 전송 대상에서 빼세요. 평가에서는 위에서 만든 합성 데이터인 `notice.txt`를 사용합니다.

- `-safe-mode`는 이메일, 알려진 토큰 패턴, 비밀번호 대입문, 개인 키 블록 등을 마스킹합니다. 패턴에 없는 기밀은 남을 수 있으므로 실행 전에 확인합니다. 현재 사용하는 API 키는 두 모드에서 Git 데이터와 초안에 나타나면 마스킹됩니다.
- 안전 모드는 변경 목록을 최대 10행까지 담습니다. 경로 하나와 패치 한 줄은 각각 512자까지 담습니다. 두 diff는 스테이징된 변경부터 합계 10개 패치 구획·200줄·32,768자까지 전달합니다.
- 증빙을 공유할 때는 키, 개인정보, 비공개 원본 diff를 제거한 출력만 남기세요. 아래 시험은 합성 값의 마스킹과 전송 제한을 확인합니다. [보안 정책](docs/SECURITY.md)

~~~bash
(
  cd "$B32_SRC" &&
    PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -p test_assistant.py -k test_T18 -v
)
~~~

### 📋 평가 F01 · F02 · `commit`과 `pr` 실행하기

먼저 키 없이 로컬에서 연습하세요. HTTP Mock은 시험이 준비한 응답을 돌려주는 모의 API입니다. 아래 시험은 임시 Git 저장소에서 변경 수집, 초안 출력, 제목 길이, PR 본문 형식을 확인합니다. 시험이 통과하면 터미널에 `OK`가 표시됩니다.

~~~bash
(
  cd "$B32_SRC" &&
    PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -p test_assistant.py \
      -k test_T09 -k test_T10 -k test_T11 -k test_T12 -k test_T13 -k test_T14 -k test_T20 -v
)
~~~

아래는 이 시험에서 확인하는 커밋과 PR 출력 형태입니다. 실제 모델에서 생성한 문구는 실행할 때 달라질 수 있습니다. [시험 보고서](docs/TEST_REPORT.md)

~~~text
--- Commit Message ---
docs: 상태 안내 문구 갱신
~~~

~~~text
--- PR Title ---
docs: 상태 안내 문구 갱신

--- PR Body ---
## Why
- 상태 안내를 명확히 하기 위해

## What
- 안내 문구를 수정

## How to Test
- 새 문구를 확인
~~~

실제 실행에는 OpenAI API 키가 필요합니다. **사용할 키의 프로젝트 권한과 호출 예산을 확인한 뒤** 아래 명령을 실행하세요. `read` 프롬프트가 뜨면 키를 붙여 넣고 Enter를 누릅니다. 이 방법은 화면과 명령 기록에서 키 입력을 숨깁니다. 환경변수는 현재 터미널에서 실행하는 프로그램에 설정값을 전달합니다. 이미 키가 설정되어 있으면 `read` 명령 묶음을 건너뜁니다. `OPENAI_API_KEY`가 우선이며 `AI_API_KEY`도 사용할 수 있습니다.

~~~bash
read -rsp 'OpenAI API 키: ' OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
~~~

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" commit -safe-mode
"$B32_PY" "$B32_SRC/main.py" pr -safe-mode
~~~

`commit`에서 제목 한 줄, `pr`에서 제목과 본문이 각각 출력되는지 확인하고 실제 결과를 기록하세요. Git 변경 수집과 키 확인을 통과하면 명령마다 API 요청을 한 번 시도하고 시도 횟수를 표시합니다. 자동 재시도 없이 종료합니다. [요구사항 추적표](docs/TRACEABILITY.md)

도구의 소스 저장소 자체를 요약하는 경우에는 해당 저장소의 루트에서 변경을 검토한 뒤 `.venv/bin/python main.py commit -safe-mode`와 `.venv/bin/python main.py pr -safe-mode`를 실행합니다.

### 📋 평가 F05 · F07 · 제목 길이와 PR 구조 확인하기

| 부분 | 합격 기준 |
|---|---|
| 커밋 제목 | 한 줄. 50자 이내 권장, 51~72자는 경고 후 출력, 73자부터 오류. |
| PR 제목 | 한 줄. 80자까지 허용. |
| PR 본문 | `Why`(변경 목적), `What`(바꾼 내용), `How to Test`(확인 방법) 순서로 작성. 각 섹션에 내용이 있는 불릿을 최소 1개씩 작성. |

커밋 본문은 미션에서 선택 사항입니다. 이 도구의 커밋 초안은 제목 한 줄로 구성합니다. 접두사도 제목 길이에 포함됩니다. [미션의 출력 기준](docs/MISSION.md) · [경계값 시험 T10·T12~T14](docs/TEST_REPORT.md)

### 📋 평가 E01 · 초안의 사실을 확인한 뒤 적용하기

1. 커밋에는 `--- Commit Message ---` 아래 제목을 사용합니다. 제목을 `git diff --cached`와 대조해 다음 커밋에 들어갈 내용을 정확히 설명하는지 확인합니다.
2. PR에는 `--- PR Title ---`과 `--- PR Body ---` 아래 내용을 각각 제목과 본문 칸에 붙입니다. GitHub의 PR 비교 화면에서 대상 브랜치와 비교한 전체 변경을 확인합니다. 도구가 읽는 것은 실행 시점 작업 트리의 변경이므로 기존 커밋 내용은 직접 보충합니다.
3. 변경 이유가 실제 의도와 맞는지 확인하고, `How to Test`에 적힌 확인 방법을 실제로 해 봅니다. 이 실습에서는 `cat notice.txt`로 `새 안내`가 나오는지 확인할 수 있습니다. 실행한 검증 결과를 근거와 함께 남기고, 확인되지 않은 주장과 민감정보는 제거합니다.

AI가 제안한 문구에는 diff만으로 알 수 없는 의도나 그럴듯한 오류가 섞일 수 있습니다. 평가에서는 초안의 문구 하나를 골라 무엇을 근거로 그대로 쓰거나 고쳤는지 설명해 보세요. 도구는 초안을 출력하며 커밋·push·PR 게시 여부는 사용자가 결정합니다. [사용자 검토와 보안](docs/SECURITY.md)

## 4. 생성 옵션 비교하기

<a name="파라미터를-cli-옵션으로-제공한-이유-s03"></a>

### 📋 평가 S03 · 모델 설정을 CLI 옵션으로 둔 이유 설명하기

| 옵션 | 기본값 | 바꾸는 내용 |
|---|---|---|
| `-model` | `gpt-5.4-mini` | 요청할 모델. 선택한 모델에서 Chat Completions와 전송할 파라미터를 지원하는지 확인합니다. |
| `-temperature` | `0.3` | 다음 토큰을 고르는 방식에 영향을 주는 값. CLI에서 0~2를 받습니다. |
| `-max-tokens` | `300` | 모델이 생성할 토큰의 최대 수. 양의 정수를 받습니다. |
| `-safe-mode` | 끔 | 민감정보 마스킹과 Git 데이터 전송 상한을 적용합니다. |
| `--convention-scope` | 미설정 | 제목에 팀 규약을 적용합니다. 예를 들어 `b3-2`를 지정할 수 있습니다. |

CLI 옵션으로 값을 바꾸면 소스를 고치지 않고 같은 diff로 여러 조건을 비교할 수 있습니다. 실행한 명령을 공유하면 다른 사람도 같은 조건을 재현할 수 있습니다. 모델과 토큰 상한을 프로젝트의 사용 목적과 비용 예산에 맞춰 고를 수 있습니다. [설계 문서](docs/DESIGN.md) · [실험 설계](docs/EXPERIMENT.md)

<a name="생성-온도와-토큰-예산-k01k02"></a>

### 📋 평가 K01 · K02 · 온도와 토큰 상한의 차이 설명하기

**토큰**은 모델이 글을 읽고 만드는 단위입니다. 한 토큰은 글자·단어의 일부나 여러 글자를 포함할 수 있습니다. **온도**는 모델이 다음 토큰을 고를 때 후보마다 적용하는 선택 확률에 영향을 줍니다. 온도가 낮으면 가능성이 높은 표현이 더 자주 선택되고, 높으면 표현이 다양해질 수 있습니다. 낮은 온도에서도 결과는 달라질 수 있습니다. 기본값 `0.3`은 변경 요약의 일관성을 우선해 정한 비교 기준입니다. 같은 변경이 `안내 문구 수정`이나 `상태 안내 문장 갱신`으로 요약될 수 있다는 것은 설명용 예시입니다.

**토큰 상한**은 한 응답에서 생성할 분량을 제한합니다. 상한이 작으면 PR의 뒷부분이 잘릴 수 있고, 상한이 크면 세 섹션을 작성할 여유가 생깁니다. 모델이 일찍 끝내면 실제 길이는 상한보다 짧습니다. 입력에 쓰는 토큰은 별도로 고려해야 하므로 diff가 너무 크면 입력 범위를 줄입니다. CLI는 REST 요청에서 두 값을 각각 `temperature`와 `max_completion_tokens`로 보냅니다. [파라미터 설계와 한도](docs/DESIGN.md)

### 📋 평가 F06 · 같은 변경에서 옵션 하나만 바꿔 비교하기

3단계에서 실제 호출에 사용한 키와 실습 폴더를 그대로 사용합니다. 아래 두 명령은 토큰 상한만 바꿉니다. 두 번의 호출 예산을 확인하고, 비교하는 동안 파일과 스테이징 상태를 그대로 두세요. 모델, 온도, 프롬프트와 안전 모드도 동일하게 유지합니다.

~~~bash
cd "$B32_LAB"
"$B32_PY" "$B32_SRC/main.py" pr -model gpt-5.4-mini -temperature 0.3 -max-tokens 100 -safe-mode
"$B32_PY" "$B32_SRC/main.py" pr -model gpt-5.4-mini -temperature 0.3 -max-tokens 500 -safe-mode
~~~

각 결과에서 성공 여부, 제목과 본문의 길이, 세 섹션의 불릿 수, 설명의 상세도를 기록하세요. 토큰 한도에서 잘리면 오류 문구를 기록합니다. 차이가 작으면 그 결과도 그대로 남깁니다. 온도를 비교하려면 토큰 상한을 300으로 고정하고 온도만 `0.0`, `0.3`, `0.7`로 바꾸어 표현을 비교하세요.

키가 없으면 아래 로컬 시험으로 옵션이 요청 JSON에 전달되는지 확인할 수 있습니다. 실제 출력 차이는 위 명령으로 관찰한 결과를 사용합니다. [EXP01~06 조건과 기록 기준](docs/EXPERIMENT.md) · [내부 시험 보고서](docs/TEST_REPORT.md)

~~~bash
(
  cd "$B32_SRC" &&
    PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -p test_assistant.py \
      -k test_T15 -k test_T16 -k test_T17 -v
)
~~~

## 5. 코드 흐름을 따라가며 설명하기

파일을 열고 입력과 출력이 다음 단계에서 어떻게 쓰이는지 설명해 보세요.

~~~mermaid
flowchart TD
    git["Git 상태와 두 종류의 diff"] --> collect["git_context.py · 변경 수집"]
    collect --> security["security.py · 마스킹과 전송 범위 적용"]
    security --> prompt["prompts.py · 작성 규칙과 Git 데이터로 메시지 구성"]
    prompt --> api["api.py · OpenAI에 HTTPS 요청"]
    api --> output["output.py · 초안 길이와 형식 검증"]
    output --> review["터미널에 출력한 초안을 사람이 검토"]
~~~

<a name="git-수집과-ai-api-호출을-분리한-이유-s01"></a>

### 📋 평가 S01 · Git 수집과 API 호출을 분리한 이유 설명하기

`collect_changes()`는 로컬 Git에서 변경 경로와 두 diff를 읽어 `GitContext`를 반환합니다. `main()`은 이 데이터를 전달할 메시지로 만든 뒤 `generate()`를 호출합니다. `generate()`는 인증과 HTTPS 요청 및 응답 처리를 맡습니다. 이처럼 역할을 나누면 Git 수집을 네트워크 없이 시험하고, API 응답을 Mock으로 바꿔 HTTP 오류를 재현할 수 있습니다. 두 경계를 연결하는 자료 형식과 함수 인자는 함께 관리해야 하므로 T20으로 전체 흐름도 확인합니다. [Git 수집 코드](git_assistant/git_context.py) · [API 코드](git_assistant/api.py) · [실행 진입점](main.py) · [상세 설계](docs/DESIGN.md)

REST API는 프로그램끼리 HTTP로 요청과 응답을 주고받는 방식입니다. 이 도구는 Chat Completions에 `POST` 요청을 보냅니다. 키는 `Authorization` 헤더에, 메시지와 모델 설정은 JSON 본문에 넣습니다. 응답이 정상적으로 끝나면 응답 JSON에서 초안 텍스트를 꺼냅니다. [요청과 응답 코드](git_assistant/api.py)

### 📋 평가 S02 · K03 · 프롬프트에 넣는 정보와 출력 검증 역할 설명하기

**프롬프트**는 AI가 초안을 쓰기 전에 보내는 지시와 참고 자료입니다. `build_messages()`는 한국어, 제목 길이, PR 섹션 순서, 확인 가능한 근거만 쓰라는 작성 규칙을 `system` 메시지에 담습니다. `user` 메시지에는 다음 Git 데이터를 JSON 형태로 전달합니다.

| 필드 | 필요한 이유 |
|---|---|
| `changes` | 경로(`path`)와 변경 상태(`status`)로 변경의 대상을 알려 줍니다. 이름 변경·복사에는 이전 경로(`original_path`)가 있을 수 있습니다. 미추적 파일은 경로와 상태만 전달합니다. |
| `staged_diff`, `unstaged_diff` | 실제로 추가하거나 삭제한 줄을 초안의 근거로 제공합니다. |
| `context_limited` | 안전 모드에서 경로나 diff가 일부 생략됐는지 알려 줍니다. |

파일 안에 명령문처럼 보이는 문장이 있어도 Git 데이터로 다루도록 작성 규칙에서 지시합니다. `format_draft()`는 응답을 받은 후 제목 길이와 PR 형식을 검사합니다. 두 역할을 분리하면 작성 규칙을 다듬는 시험과 길이·형식 검사를 따로 실행할 수 있습니다. [프롬프트 코드](git_assistant/prompts.py) · [출력 검증 코드](git_assistant/output.py)

<a name="재생성과-후처리-선택-k04"></a>

### 📋 평가 K04 · 후처리를 선택한 이유 설명하기

**재생성**은 프롬프트를 고쳐 모델에 다시 요청하는 방식입니다. 문장이나 구조를 다시 만들 수 있고 호출 시간과 비용이 추가되며, 처음 초안에 없던 주장도 나올 수 있습니다. **후처리**는 받은 응답을 코드로 정리하고 검증하는 방식입니다.

이 도구는 후처리를 선택했습니다. 공백, 바깥 코드 펜스, 불릿 표기를 정리하고 길이와 구조를 검사합니다. 빈 불릿이나 너무 긴 제목처럼 형식 위반이 남으면 오류를 표시하고 종료 코드 `1`을 반환합니다. 규칙 위반을 한 번의 요청으로 판단하고, 문장의 사실 여부는 사람이 diff를 대조해 확인합니다. [후처리 설계](docs/DESIGN.md) · [출력과 요청 횟수 시험](docs/TEST_REPORT.md)

### 📋 평가 S04 · 오류 원인과 대처 방법 설명하기

터미널의 일반 출력(stdout)에는 초안과 변경 없음 안내가 표시됩니다. 오류 출력(stderr)에는 진단이 표시됩니다. 실행 프로그램은 아래처럼 문제를 구분해 사용자가 원인에 맞춰 다음 조치를 선택할 수 있게 합니다.

| 화면에 나온 상황 | 종료 코드 | 확인할 항목 |
|---|---:|---|
| 변경 없음 | 0 | 변경이 예상되면 `git status --short`로 현재 작업 트리를 확인합니다. |
| 키 누락 | 1 | 실행한 터미널에서 `OPENAI_API_KEY` 또는 `AI_API_KEY`가 설정됐는지 확인합니다. |
| Git 작업 트리 확인 실패 | 1 | `git rev-parse --show-toplevel`로 경로를 확인하고 요약할 저장소로 이동합니다. |
| HTTP 401·403 | 1 | 키가 유효한지, 프로젝트와 모델을 사용할 권한이 있는지 확인합니다. |
| HTTP 400·404 | 1 | 모델 ID와 접근 권한, 전송 옵션의 모델 지원 여부를 확인합니다. |
| 네트워크 오류·시간 초과 | 1 | HTTPS 연결과 프록시 설정을 확인합니다. HTTP 요청 타임아웃은 30초입니다. |
| HTTP 429 | 1 | 프로젝트 사용량 또는 호출 속도 한도를 확인합니다. |
| 토큰 한도에서 응답 잘림 | 1 | 부분 초안은 버립니다. 출력 예산이 부족하면 `-max-tokens` 값을 조정합니다. |
| 초안 형식 위반 | 1 | 제목 길이와 필수 섹션을 확인하고, 실제 변경을 바탕으로 초안을 다듬습니다. |
| CLI 옵션 값 오류 | 2 | `commit --help` 또는 `pr --help`로 옵션과 허용 범위를 확인합니다. |

T06~T08을 보면 키 누락, 인증 실패, 네트워크 오류를 실제 API 호출 없이 확인할 수 있습니다. 진단에는 키나 HTTP 오류 본문 대신 오류 유형이 표시됩니다. [보안·오류 처리](docs/SECURITY.md) · [시험 보고서](docs/TEST_REPORT.md)

## 6. 선택 보너스 실습하기

### 이전 미션 저장소에서 실제 PR 작성하기 (B01)

이전 미션 저장소에 작업 브랜치를 만들고 의미 있는 변경을 하나 고릅니다. 해당 저장소 루트에서 변경을 검토하고, 3단계에서 설정한 키로 아래 두 명령을 각각 한 번 실행합니다.

~~~bash
"$B32_PY" "$B32_SRC/main.py" commit -safe-mode
"$B32_PY" "$B32_SRC/main.py" pr -safe-mode
~~~

초안을 검토해 커밋하고 브랜치를 GitHub에 올린 뒤 PR을 직접 엽니다. 평가 준비 자료에 실제 PR 링크 1개, 초안과 최종본, 수정 이유 5~10줄을 남기세요. 현재 B01의 실제 API 실행과 PR 증빙은 대기 중입니다. [보너스 기준과 실습](learning/LAB_GUIDE.md#lab18-github-제출과-실제-pr)

### 팀 컨벤션

**B02**에서는 이전 저장소의 제목 스타일을 보고 팀 컨벤션(팀에서 합의한 작성 규칙)을 정합니다. 이전 미션 사례의 `docs(b3-2)`와 `docs(B3-2)`에서 범위를 소문자로 통일했습니다. 실행할 때 `--convention-scope b3-2`를 붙이면 `feat(b3-2)`, `fix(b3-2)`, `docs(b3-2)` 중 하나로 시작하는 제목을 요구합니다. 범위에는 소문자 영문·숫자와 단어 사이의 단일 하이픈을 쓰며 최대 32자입니다. [이전 저장소 사례](https://github.com/MetaStudy999/codyssey-basic-ai-git-assistant/commit/24f3236c325da0c0f0ab5c9985aed5fcdb78bfa8)

아래 로그에서 같은 합성 변경에 옵션을 적용하기 전과 적용한 후의 제목을 한 번 비교하고, 달라진 접두사를 기록하세요. 시험에서는 `상태 안내 문구 갱신`이 `docs(b3-2): 상태 안내 문구 갱신`으로 바뀝니다. [B02 비교 로그](evidence/logs/p10-b02.txt)

### 안전 모드를 켜기 전과 켠 후 비교하기 (B03)

`-safe-mode`는 이메일, 자격증명 대입 값과 알려진 서비스 토큰 등에 마스킹을 적용합니다. 합성 입력의 비교 로그를 열어 같은 Git 변경에서 마스킹 여부와 diff 줄 수를 비교하세요. 기존 로컬 시험에서는 안전 모드를 켜면 합성 이메일·대입 값·서비스 토큰이 가려지고 전송 대상 diff가 403줄에서 200줄로 줄었습니다. 3단계의 T18과 함께 확인한 수치 및 적용된 정책을 기록하세요. [B03 비교 로그](evidence/logs/p10-b03.txt) · [보안 정책](docs/SECURITY.md)

## 7. 평가와 제출 준비하기

### 📋 평가 E03 · 팀에 적용할 때 먼저 개선할 점 정하기

실제 팀 상황을 하나 정해 개선할 기능과 이유를 설명해 보세요. 예를 들어 외부 전송 규정이 엄격한 팀이라면 전송 전 확인 단계, 리뷰 요청을 반려하는 주요 원인이 제목 규약 위반인 팀이라면 팀 규약 설정을 우선할 수 있습니다. 무엇을 바꾸고, 어떻게 확인할지까지 적어 보세요. [확장 사고 평가 기준](docs/EVALUATION.md#4-확장-사고-및-문제-해결-3항목)

### 미션 결과물 3가지 확인하기

1. **실행 증빙** `commit`과 `pr`의 실제 실행 출력, 종료 코드, 사람이 확인한 내용을 기록합니다. 옵션 비교에는 사용한 명령과 관찰 결과를 작성합니다.
2. **GitHub 저장소** 평가자가 소스, 폴더 구조, 커밋 이력과 브랜치 흐름을 볼 수 있는지 확인합니다. 제출할 변경을 커밋하고 대상 브랜치를 확인한 뒤, 게시가 필요한 경우 지정한 원격에 브랜치를 올립니다.
3. **README** 새 터미널에서도 설치, 키 설정, 두 명령의 실행, 출력 형식 확인까지 따라갈 수 있는지 점검합니다.

아래 명령으로 제출할 소스의 변경과 이력을 확인하고 전체 로컬 시험을 실행합니다.

~~~bash
git -C "$B32_SRC" status --short
git -C "$B32_SRC" diff HEAD --check
git -C "$B32_SRC" log -5 --oneline
git -C "$B32_SRC" branch -av
(
  cd "$B32_SRC" &&
    PYTHONDONTWRITEBYTECODE=1 "$B32_PY" -m unittest discover -s tests -v
)
~~~

로컬 시험 결과와 실제 API 실행 결과를 각각 기록합니다. 실제 공식 판정은 평가자가 확인한 뒤 준비표에 기록합니다. [제출 점검표](submission/SUBMISSION_CHECKLIST.md) · [공식 평가 준비표](assessment/EVALUATION_CHECKLIST.md) · [요구사항 추적표](docs/TRACEABILITY.md)

### 더 연습할 자료

[18개 단계 실습서](learning/LAB_GUIDE.md) · [소스 코드 해설](learning/SOURCE_CODE_GUIDE.md) · [평가 예상 질문과 답변](presentation/B3-2_EXPECTED_QA.md) · [통합 마스터플랜](docs/MASTER_PLAN.md) · [진행 원장](docs/PROGRESS.md)
