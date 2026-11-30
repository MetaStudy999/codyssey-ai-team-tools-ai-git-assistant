# B3-2 진행 원장

2026-11-30 · 실행 관리자 M00 · 기준 커밋 `d3bf5e5`

P00의 읽기 전용 조사와 장별 배정을 인수했다. 1~3장은 인수 범위이며 공식 평가 결과는 별도로 추적한다. 상세 책임 배정은 [제12부](master-plan/PART_12_MANAGEMENT.md)를 참조한다.

| Phase · 장 | 담당 | 상태와 근거 | 다음 작업 |
|---|---|---|---|
| P01 · 4 | TEAM02 · A10/A03 | Ubuntu 24.04.5/OrbStack, Python 3.12.3, Git 2.43.0, Codex CLI 0.172.0, VS Code 명령 확인. 기존 Git 작업 트리 clean. `python3 -m venv --without-pip` 실행 성공. 기본 venv는 ensurepip 패키지 부재로 실패. GitHub MCP로 기존 원격 저장소 메타데이터 조회. | P02 설계. 로컬 API 키 미설정 및 실호출 미승인 기록. |
| P02 · 5~6 | TEAM02 · A02/A03 | 표준 라이브러리 `argparse`, `subprocess`, `urllib` 사용. 데이터는 CLI → Git 수집 → 전송 정책 → 프롬프트 → REST → 구조 검증 → stdout 순서로 이동한다. Git, HTTP, 프롬프트, 출력 경계를 각각 검증한다. | P03 Git 수집 및 단위 확인. |
| P03 · 7 | TEAM03 · A04 (하위 에이전트) | `git_assistant/git_context.py`. 임시 Git 작업 트리 시험 2회 성공. 첫 커밋 전 상태, 비저장소, 하위 경로, staged/unstaged, 공백·한글·줄바꿈 포함 경로, rename, 미추적 내용 제외, intent-to-add, 외부 diff 비활성화를 확인했다. | A05 REST 구현에 `GitContext` 전달. |
| P04 · 8 | TEAM03 · A05 (하위 에이전트) | `git_assistant/api.py`. HTTP 전송 경계 Mock에서 URL, 인증 헤더, 모델/온도/토큰 매핑, 30초 제한, 단일 요청, 대표 HTTP/네트워크 오류, 잘린 응답과 비밀정보 미노출을 확인. | 실제 인증·호출은 BLOCKED. 키와 호출 승인 부재. |
| P05 · 9 | TEAM03 · A06 (논리 역할) | `git_assistant/prompts.py`. 시스템 지시와 JSON Git 증거를 분리하고 제목·PR 약속을 구체화. 메시지 구성 실행 확인. | P08에서 데이터 경계와 인젝션 문구 처리 시험. |
| P06 · 10~12 | TEAM03 · A03 (논리 역할) | `main.py`, `git_assistant/output.py`. `python3 main.py --help`, venv의 `commit -h`와 PR 포맷터 직접 실행 성공. | CLI 통합과 길이·형식 실패를 P08에서 검증. |
| P07 · 13~14 | TEAM04 · A07 (하위 에이전트), A08/M00 (논리 역할) | `git_assistant/security.py`, `.gitignore`, `.env.example`, `docs/SECURITY.md`. 합성 암호·토큰·이메일·PEM 마스킹과 묶음 한도 시험 성공. 키 누락 상태의 `pr -safe-mode` 종료 `1` 확인. | P08의 실제 Git + HTTP Mock 회귀 시험. |
| P08 · 15~16 | TEAM05 · A08 (하위 에이전트) | `tests/test_assistant.py`. `python3 -m unittest discover -s tests -v` 종료 `0`, 20개 성공. `evidence/logs/p08-unittest.txt`. T20은 실제 로컬 Git과 HTTP 전송 Mock, 원격·인덱스 미변경 확인. | 실제 API 구간은 BLOCKED. |
| P09 · 17 | TEAM05 · A05/A06/A08 | `docs/EXPERIMENT.md`. 같은 합성 diff에 대해 EXP01~06의 요청 파라미터 매핑을 T15/T16으로 확인. 실모델 출력·시간·비용은 미관측. | 승인·인증 후 실제 조건 비교. |
| P10 · 18~20 | TEAM06 · A10/A02/A09 (논리 역할) | `README.md`, `requirements.txt`, 설치 및 Help 실행 확인. GitHub MCP의 최신 `main` 커밋이 로컬 기준 `d3bf5e5`와 일치. | 초기 확인 당시 관리형 `.git` 쓰기 제한 및 로컬 `gh` 인증 오류가 있었다. 사용자 요청 후 별도 확인에서 공개 반영 성공. |
| P10 · 21 | TEAM07 · A10 (논리 역할) | B01 후보 저장소의 공개 이력과 사용 제한 확인. 실제 초안 생성 및 PR은 BLOCKED. | 승인된 대상 브랜치에서 검토, 인증된 API 생성, 학습자가 PR 작성. |
| P10 · 22~23 | TEAM07 · A06 (하위 에이전트), A07/M00 (논리 역할) | B02 `--convention-scope` 및 Mock 전후 비교, B02 3개와 회귀 4개 성공. B03 합성 패치 OFF 403줄, ON 200줄, 세 패턴 마스킹. | P13의 독립 검토로 확인. |
| P11 · 24~27 | TEAM08 A13 및 TEAM09 A14 (하위 에이전트) | `learning/` 교재·18개 실습 및 코드 해설 작성. 학습 PPTX 100장과 노트 100개 구조 확인. 신규 로컬 실습 예제를 실행하고 기존 시험 증거를 재사용. | 학습자가 설명·실습을 직접 수행. |
| P12 · 28~32 | TEAM09 A15/M00 (논리 역할), TEAM10 A17 (하위 에이전트) | 발표 PPTX 20장·노트 20개 및 네 대본 유형. 15분 대본과 PPTX 노트 일치 및 900초 확인. 170개 문제·정답/해설 일대일 대조, 모의 평가 3개 양식, 18개 항목 색인 및 Q&A 작성. | 학습자 모의 평가 및 PowerPoint 발표자 보기 확인 대기. |
| P13 · 33~35 | TEAM11 A09/A10 (논리 역할) | `evidence/`의 정제 로그·SHA-256, 최종 보고서와 제출 ZIP. | 공식 평가 제출 대기. |
| P00~P13 · 36~38 | TEAM12 · M00 | 기존 14 Phase·13팀·18개 역할·8개 관문 유지. 작업 트리 변경과 시험·외부 의존성 기록. | 차단 해제 시 영향 항목만 검증. |
| P13 · 39~40 | TEAM13 A12 (독립 하위 에이전트), A11 (논리 역할) | A12의 새 venv/임시 Git 확인 및 독립 구조 검사. 색인 참조 6건 수정 확인. `ai-team/INDEPENDENT_REVIEW.md`. | 공식 평가 요청·판정 및 미션 종료는 대기. |

공식 미션 PDF 본문과 지정 폴더의 `EVALUATION.md`에서 로컬 기능 기준과 18개 항목을 대조했다. P00 조사 범위는 인수 기록을 참조했다. ChatGPT에서는 등록 프로젝트 `tools.ai-git-assistant`의 기존 MCP `project_file_read`에 상대 경로 `docs/PROGRESS.md`를 전달한다. 초기 원장 읽기와 페이지 오프셋 반환을 확인했다.

P03/P04/P07 및 B02는 개발 전문 하위 에이전트, P08·문제집은 시험·평가 하위 에이전트, P11 교재와 PPTX는 집필·제작 하위 에이전트가 각각 작업했다. A12는 구현·자료 작성에 참여하지 않은 다른 에이전트다. 나머지 배정은 M00이 기존 18개 논리 역할로 수행했다.

변경 파일은 `main.py`, `git_assistant/`, `tests/`, README·환경 예시, `docs/` 결과 문서와 RTM, `learning/`, `presentation/`, `assessment/`, `evidence/`, `ai-team/`, `submission/`에 있다. 13개 부별 기준 문서는 기존 작업 트리에서 읽었다. 사용자 요청에 따라 코드와 산출물 50개를 커밋해 `git push origin main:main`으로 반영했다. `git ls-remote origin refs/heads/main`에서 반영 SHA를 확인했다. [GitHub 반영 커밋 `db30320`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-git-assistant/commit/db303206cecaa7d1681bbe4fad913e25756de1a0)

[최종 보고서](FINAL_REPORT.md) · [RTM](TRACEABILITY.md) · [실행 증빙](../evidence/manifest.json) · [제출 점검표](../submission/SUBMISSION_CHECKLIST.md)

## P13 AI 사전평가 보완

2026-11-30 18:34:58 KST에 받은 AI 사전평가는 12/16 PASS(75%)였다. 로컬 `main`의 깨끗한 작업 트리에서 `git pull --ff-only origin main`으로 기준 `2de0a0e`가 최신임을 확인했다.

| 담당 | 이번 보완에서 수행한 일 |
|---|---|
| M00 · A08/A09/A11/A13 논리 역할 | 범위 통제, README의 16개 대응 항목과 코드 대조, 생성 온도 교재 검토, 기존 시험 근거 연결, RTM·보고서·제출본 통합 |
| A02/A03/A04/A05/A06 · 설계 담당 하위 에이전트 | Git 수집·HTTP 경계, CLI 옵션, 샘플링, 프롬프트·후처리의 선택 근거를 설계 문서에 반영 |
| A09/A11 · 자료 담당 하위 에이전트 | 기존 교재·예상 질문과 해당 슬라이드·발표자 노트·대본의 설명 보완 |
| A12 · 독립 하위 에이전트 | 보완 작성과 분리된 검토로 소스 일치, 기존 증거 범위, 자료 수량과 제출본 무결성을 대조 |

재평가용 근거는 README, 상세 설계, 해당 학습·발표 자료와 RTM에 연결했다. [P13 결과](FINAL_REPORT.md#p13-ai-사전평가-보완) · [독립 검토](../ai-team/INDEPENDENT_REVIEW.md)
