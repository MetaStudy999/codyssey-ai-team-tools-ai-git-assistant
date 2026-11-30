# B3-2 AI Git Assistant 최종 보고서

2026-11-30 · M00 · 로컬 수행 결과 · 기준 커밋 `d3bf5e5`

## 결과 요약

기존 Git 작업 트리에 커밋·PR 초안 CLI를 구현했다. 내부 필수 시험 T01~T20이 모두 통과했고, B02 추가 시험 3개와 영향 범위의 회귀 4개가 통과했다. 실제 Git 작업 트리와 HTTP 전송 Mock을 연결한 T20에서 두 초안의 출력과 로컬 HEAD·인덱스·임시 원격 refs 미변경을 확인했다. 소스와 자료는 GitHub `main`에 반영했다. 실제 AI API 연동, 학습자 모의 평가 및 공식 평가는 대기다. [GitHub 반영 커밋 `db30320`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-git-assistant/commit/db303206cecaa7d1681bbe4fad913e25756de1a0)

학습 PPTX 100장, 발표 PPTX 20장, 개별 내장 발표자 노트 120개, 학습용 대본 및 5·10·15·30분 발표 대본, 18개 실습, 170문항과 정답·해설을 작성했다. 평가 발표용 노트는 900초이며 15분 대본과 일치한다. A12는 구현자와 분리된 하위 에이전트로 증거와 파일을 검토했다. [시험 보고서](TEST_REPORT.md) · [독립 검토](../ai-team/INDEPENDENT_REVIEW.md)

## 13부 결과

| 부·장 | Phase·팀 | 완료한 작업과 남은 조건 |
|---|---|---|
| 01 · 1~3 | P00 · TEAM01 | 이전 읽기 전용 조사와 조직 배정을 인수. 공식 미션 PDF 및 지정 평가표의 요구와 ID 18개를 대조. |
| 02 · 4~6 | P01–02 · TEAM02 | OrbStack Ubuntu 24.04.5, Git 2.43.0, Python 3.12.3, Codex 0.172.0 및 VS Code 명령 확인. 표준 라이브러리 CLI, 데이터 흐름, 인터페이스 설계. 기본 venv의 ensurepip 부재를 pip 없는 venv로 해결. |
| 03 · 7~12 | P03–06 · TEAM03 | Git 상태·diff, REST, 역할별 프롬프트, commit·pr, 포맷터 작성. 로컬/Mock 증거 확보. 실제 인증된 API 요청은 BLOCKED. |
| 04 · 13~14 | P07 · TEAM04 | 활성 키 마스킹, 안전 모드 패턴·예산, 정제 오류 및 출력 제어문자 차단 구현·시험. |
| 05 · 15~17 | P08–09 · TEAM05 | 내부 T01~T20 성공. EXP01~06의 요청값 전달 확인. 모델의 실제 효과·사용량·비용은 미관측. |
| 06 · 18~20 | P10 · TEAM06 | 체크아웃의 기준과 GitHub 최신 커밋을 대조. README·구조·venv 명령 검증. 사용자 요청 후 소스와 자료의 GitHub `main` 반영 및 원격 SHA 검증을 완료. |
| 07 · 21~23 | P10 · TEAM07 | B01 후보와 이력 확인, 실제 PR은 BLOCKED. B02 선택 규약은 Mock으로 내부 검증. B03 전송 마스킹과 줄 수 비교 완료. |
| 08 · 24~26 | P11 · TEAM08 | 이론·소스 해설·한영 용어·학습 체크리스트 및 LAB01~18 작성. 로컬 실습 예제 실행. 학습자 직접 수행은 대기. |
| 09 · 27~29 | P11–12 · TEAM09 | 100장+20장과 120개 내장 노트 확인. 4종 발표 대본·학습 대본·시연·시각 자료 작성. PowerPoint 발표자 보기는 REVIEW. |
| 10 · 30~32 | P12 · TEAM10 | 공식 항목 18개, 170문항·해설, 모의 평가 3회 양식 구성. 모의 평가 시행·구술 점수는 대기. |
| 11 · 33~35 | P13 · TEAM11 | 정제 로그, SHA-256 명세, 제출 ZIP을 GitHub에 반영. 공식 평가 제출은 대기. |
| 12 · 36~38 | P00–13 · TEAM12 | 기존 14 Phase, 13개 팀, M00/A01~A17, 8개 관문을 유지. 인수인계와 실행 상태를 진행 원장에 기록. |
| 13 · 39~40 | P13 · TEAM13 | A12 독립 검토와 발견된 슬라이드 색인 6건 수정 확인. 평가 18개 실제 결과와 미션 종료 판정 대기. |

[진행 원장](PROGRESS.md) · [요구사항 추적표](TRACEABILITY.md) · [공식 평가 준비표](../assessment/EVALUATION_CHECKLIST.md)

## 구현과 검증 판단

응용 프로그램은 Python 표준 라이브러리로 CLI 입력, Git 수집, API 전송과 출력 검사를 연결한다. 직접 설계한 기본 조합은 OpenAI Chat Completions의 `gpt-5.4-mini`, 온도 0.3, 출력 상한 300이다. 커밋을 제목형으로 구현하고, PR은 Why·What·How to Test를 강제한다. 후처리는 공백과 출력 구획을 정리하며 필수 구조가 훼손된 응답을 오류로 반환한다. 응답 재요청 없이 1회 호출 계약을 적용했다. [요구 분석·설계](DESIGN.md)

Git 컨텍스트는 staged 및 unstaged의 패치를 구분하고 미추적 파일의 이름만 보낸다. 시스템 지시와 저장소 JSON을 분리했다. 선택적 컨텍스트를 실제 코드와 역할 배정 모두에 적용했고, 기존 Git·MCP·unittest 및 진행 원장을 사용했다. [보안·오류](SECURITY.md) · [팀 배정](master-plan/PART_12_MANAGEMENT.md)

EXP01~06은 동일한 합성 diff와 고정 Mock에서 요청 직렬화만 확인했다. 데이터 보안은 실제 키를 사용하지 않고 합성 값으로 비교했다. B02는 이전 저장소 이력의 범위 접두사를 바탕으로 `--convention-scope b3-2`를 제공하며, 같은 Git 입력의 적용 전후를 Mock으로 대조했다. B03은 합성 ON/OFF에서 403줄이 200줄로 줄고 이메일·토큰·비밀번호 대입 세 유형이 마스킹됨을 확인했다. [실험 설계와 상태](EXPERIMENT.md) · [규약 비교](../evidence/logs/p10-b02.txt) · [안전 모드 비교](../evidence/logs/p10-b03.txt)

A12는 별도 임시 Git 작업 트리와 새 venv에서 도움말·변경 없음·키 누락을 직접 확인했다. 3.10 문법 검사는 통과했고 실제 실행 증빙은 3.12.3에서 얻었다. P12에서는 스크립트와 ZIP 구조로 두 PPTX를 읽었고, 표본 6장을 한글 글꼴로 별도 렌더링해 배치와 상대 크기를 확인했다. 미리보기는 P12 표본이며 평가 5번의 보완 전 문구를 담고 있다. PowerPoint 자체 글꼴·발표자 보기 동작은 대기다. [P12 PPTX 구조 로그](../evidence/logs/p12-pptx.txt) · [P12 슬라이드 미리보기](../presentation/visuals/B3-2_SLIDE_PREVIEW.png)

## 완료에 남은 항목

| 항목 | 상태·근거 | 완료 조건 |
|---|---|---|
| 실제 API·F06 파라미터 효과·EXP01~06 | BLOCKED · 환경변수 키와 실제 호출 승인 부재. | 승인된 프로젝트 키와 호출 한도를 확인하고 같은 합성 변경으로 commit/pr 및 실험을 실행. |
| 공식 제출 | 대기 · 소스와 제출 ZIP의 공개 GitHub 반영 완료. | 공식 평가 제출 승인 및 평가자 열람 확인. |
| B01 실제 PR | BLOCKED · 이전 저장소 후보만 읽기 확인. 승인·실제 API·사람의 PR 작성 및 검토 필요. | 대상 브랜치에서 의미 있는 변경을 시험하고 실제 생성 초안과 최종 PR의 수정 비교 5~10줄 및 링크 보존. |
| 학습자 실습·모의 평가 및 PPTX 발표자 보기 | BLOCKED/REVIEW · 자료와 구조 확인 완료. 학습자가 직접 실행·구술하거나 PowerPoint 뷰어에서 발표자 노트와 표시 확인 필요. | 3개 모의 평가 결과와 사용자 확인을 기록. |
| 공식 평가 18개 | BLOCKED · 평가 요청과 평가자 결과 수신 대기. 항목별 실제 판정은 모두 UNKNOWN. | 승인된 제출본으로 공식 평가를 받고 18개 판정 및 피드백을 기록. |

## P13 AI 사전평가 보완

2026-11-30 18:34:58 KST에 받은 사전평가 결과는 12/16 PASS(75%)였다. 아래 네 항목의 설계 근거를 보완했고, 기존 12개 항목은 동일한 소스·시험 근거에 README의 사용법, 오류 해결, 컨텍스트와 사용자 검토 설명을 보강했다. 재평가를 요청할 자료를 갖췄으며 실제 재평가 결과는 대기다. 공식 평가 18개 추적과 항목별 UNKNOWN 상태를 유지한다. [RTM](TRACEABILITY.md)

| 사전평가·공식 ID | 보완한 항목과 근거 |
|---|---|
| #8 · S01 | 관심사 분리와 단일 책임, 모듈별 책임과 연결 비용. T03·T04·T20. [README](../README.md#git-수집과-ai-api-호출을-분리한-이유-s01) · [설계](DESIGN.md#s01-git-수집과-ai-api-호출-분리) |
| #10 · S03 | 세 CLI 옵션, 단일 변수 비교와 재현 조건. T15~T17, EXP01~06. [README](../README.md#파라미터를-cli-옵션으로-제공한-이유-s03) · [설계](DESIGN.md#s03-api-파라미터를-cli-옵션으로-제공한-이유) |
| #12 · K01 | 온도의 샘플링 영향, 기본값 0.3, 설명용 비교와 출력 예산. T15, EXP01~03. [README](../README.md#생성-온도와-토큰-예산-k01k02) · [설계](DESIGN.md#k01-temperature의-영향과-기본값) |
| #15 · K04 | 재생성과 후처리 비교, 한 번의 요청과 규칙 기반 검증 선택. T10·T12~T14·T19·T20. [README](../README.md#재생성과-후처리-선택-k04) · [설계](DESIGN.md#k04-재생성과-후처리-선택-근거) |

네 주제를 기존 교재·예상 Q&A와 학습 20·32·39·58번, 평가 5·11·12번 슬라이드의 설명과 내장 노트에 반영했다. 학습용 대본과 5·10·15·30분 발표 대본을 함께 보완했다. 학습 100장, 평가 20장, 내장 노트 120개, 15분 대본 900초 및 기존 문제·정답 170쌍을 확인했다. [이론 교재](../learning/THEORY_BOOK.md) · [예상 Q&A](../presentation/B3-2_EXPECTED_QA.md) · [독립 검토](../ai-team/INDEPENDENT_REVIEW.md)

소스와 시험 파일은 기존 내부 검증본과 같다. 보완 범위의 명령 예시와 자료·제출본을 검사하고 T01~T20은 기존 로그를 사용했다. 기존 실행 로그와 이전 제출본은 Git 이력의 `2de0a0e`에서 확인할 수 있다. 실제 모델 실행 및 비교, B01 실제 PR, 학습자 수행, 발표자 보기 및 공식 평가는 위 표의 조건이 충족되면 확인한다. [시험 보고서](TEST_REPORT.md) · [제출 ZIP](../submission/B3-2_SUBMISSION.zip) · [증빙 명세](../evidence/manifest.json)

## 인수 파일

- [제출 패키지](../submission/B3-2_SUBMISSION.zip) · [제출 점검표](../submission/SUBMISSION_CHECKLIST.md) · [증빙 SHA-256](../evidence/manifest.json)
- [학습 PPTX](../presentation/B3-2_LEARNING_100.pptx) · [평가 발표 PPTX](../presentation/B3-2_EVALUATION_20.pptx) · [슬라이드 색인](../presentation/SLIDE_EVALUATION_MATRIX.md)
- [18개 실습](../learning/LAB_GUIDE.md) · [170문항](../assessment/QUESTION_BANK_170.md) · [정답·해설](../assessment/ANSWERS.md)

공식 원본과 개인 식별 정보는 지정 Google Drive에서 관리한다. ChatGPT는 등록 프로젝트 `tools.ai-git-assistant`의 `project_file_read`에 `docs/PROGRESS.md` 또는 이 보고서 상대 경로를 전달해 읽을 수 있다.
