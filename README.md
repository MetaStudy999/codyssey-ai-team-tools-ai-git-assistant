# B3-2 AI Git Assistant

Git 작업 트리의 변경 내용을 읽고 OpenAI REST API로 커밋 메시지나 풀 리퀘스트(PR) 초안을 만든다. 터미널에서 결과를 검토하고 복사할 수 있다. [통합 마스터플랜](docs/MASTER_PLAN.md) · [요구사항 추적표](docs/TRACEABILITY.md) · [진행 원장](docs/PROGRESS.md)

## 설치

Python 3.10 이상과 Git이 필요하다. 실행과 시험에는 Python 표준 라이브러리를 사용한다. 소스가 있는 체크아웃의 루트에서 다음을 실행한다.

~~~bash
python3 --version
git --version
python3 -m venv --without-pip .venv
source .venv/bin/activate
python main.py --help
~~~

실제 호출에는 권한과 사용량 한도가 확인된 API 키가 필요하다. Bash에서는 값을 직접 입력해 화면과 명령 기록에 남기지 않을 수 있다.

~~~bash
read -rsp 'OpenAI API key: ' OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
~~~

`AI_API_KEY`도 호환용으로 읽는다. 두 변수가 있으면 `OPENAI_API_KEY`를 우선한다.

## 사용

신뢰하는 작업 트리의 루트에서 실행한다. 다른 저장소에 적용하려면 그 작업 트리로 이동한 뒤 소스 체크아웃의 `main.py`를 절대 경로로 실행한다.

~~~bash
git status --short
git diff --cached
git diff
python main.py commit
python main.py pr -safe-mode
python main.py pr -model gpt-5.4-mini -temperature 0.2 -max-tokens 500 -safe-mode
~~~

| 옵션 | 의미와 기본값 |
|---|---|
| `-model` | Chat Completions 및 온도를 지원하는 모델. 기본 `gpt-5.4-mini`. |
| `-temperature` | 샘플링 온도 0~2. 기본 0.3. |
| `-max-tokens` | 출력 상한. 기본 300. REST의 `max_completion_tokens`로 전달. |
| `-safe-mode` | 감지된 민감정보를 마스킹하고 Git 문맥을 제한. |
| `--convention-scope` | 선택한 팀 범위를 제목에 적용. 예시 `b3-2`. |

staged와 unstaged diff는 별도로 수집한다. 미추적 파일은 이름만 수집한다. 하위 모듈의 내부 변경은 생략하고 상위에서 바뀐 커밋 포인터는 수집한다. 변경이 없으면 키 확인과 API 호출 없이 종료한다.

### 합성 diff의 HTTP Mock 출력 예시

내부 시험 T09와 T11은 다음 형식과 합성 변경의 일치를 확인했다. [시험 결과](docs/TEST_REPORT.md)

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

제목은 커밋 50자 권장·72자 최대, PR 80자 최대다. PR의 세 헤더와 각각의 불릿을 확인한다. 형식 문제가 남으면 오류로 종료한다. 적용 전에 Why의 근거, What의 사실, How to Test의 제안을 실제 변경에 대조한다.

### 팀 컨벤션

이전 미션 저장소의 `docs(b3-2): …`와 `docs(B3-2): …`를 참고해 소문자 범위와 `feat`, `fix`, `docs` 유형을 선택했다. 예를 들어 `python main.py commit --convention-scope b3-2 -safe-mode`를 실행하면 `docs(b3-2): …`와 같은 제목을 요구한다. PR에도 같은 규칙을 적용하며 접두사는 제목 길이에 포함한다. 범위는 소문자 ASCII 문자·숫자와 내부 단일 하이픈으로 최대 32자다. [이전 저장소 사례](https://github.com/MetaStudy999/codyssey-basic-ai-git-assistant/commit/24f3236c325da0c0f0ab5c9985aed5fcdb78bfa8)

### 안전 및 비용

안전 모드는 이메일과 알려진 키 패턴 등을 마스킹한다. 상태 10행, staged 우선으로 두 diff를 합쳐 패치 구획 10개·200줄·32,768자, 한 줄 512자까지 전송한다. 활성 API 키는 두 모드에서 마스킹한다. 패턴 밖 기밀과 민감한 파일명은 호출 전에 검토한다. 명령은 요청 시도 횟수를 stderr에 기록하며 자동 재시도 없이 한 번 호출한다. [보안·오류 안내](docs/SECURITY.md) · [모델과 파라미터](docs/DESIGN.md)

## 로컬 시험

~~~bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
~~~

임시 Git 저장소와 HTTP Mock을 사용한다. 종료 `0`은 성공 또는 변경 없음, `1`은 Git/API/출력 오류, `2`는 입력 오류다. 401/403이면 키·프로젝트 권한, 400/404이면 모델과 옵션, 429이면 사용량·속도 한도, 잘린 응답이면 토큰 한도와 컨텍스트를 확인한다.

공식 원본과 비공개 증빙은 지정 Google Drive 폴더에서 관리한다.
