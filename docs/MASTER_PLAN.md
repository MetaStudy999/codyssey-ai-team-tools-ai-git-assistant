# B3-2 통합 수행 마스터플랜 V1.1 (범위 유지·품질 보완판)

- 기준일: 2026-11-30
- 미션: AI Git Assistant — 내가 고친 코드 설명을 AI가 대신 써주는 도우미 만들기
- 상태: 계획 문서. 구현, 시험, 교재 제작, 공식 평가의 완료를 주장하지 않는다.
- 기준: 공식 MISSION.pdf 및 EVALUATION.md (지정 Google Drive에 원본 별도 관리).
- 공식 학습시간: 40시간. Python 3.10 이상, 터미널 CLI, 웹 화면 불필요.
- 범위: 13부 40장, 14 Phase(P00~P13), M00/A01~A17 18개 논리적 역할, 공식 평가 18개, 보너스 3개, 내부 필수 시험 20개 이상, 학습용 100장 및 발표용 20장, PPTX 내장 노트 120개, 평가 문제 170문항, 15분 발표 가정. 수량 확대 없이 보너스를 포함한다.
- 공식 필수 결과물: 실제 AI API 연동 및 자동화 실행, GitHub 소스 저장소, 재현 가능한 README.
- 내부 학습·발표 자료는 추가 수행 목표이며 공식 의무사항 또는 공식 채점 배점이 아니다.

## 운영 원칙 및 제약

1. 기존 저장소·정상 코드·PASS 증빙을 보존하고 실제 상태를 먼저 읽기 전용으로 조사한다. 중복 개발, 불필요한 세션·신규 저장소·운영 인프라 확장 금지.
2. iMac OrbStack Ubuntu, ChatGPT, Codex, VS Code, 기존 MCP를 활용한다. MCP의 대상 프로젝트·경로 승인 범위를 확인하고 제한을 우회하지 않는다. 접근 차단 시 BLOCKED 및 원인을 기록한다.
3. Git 수집은 git status/git diff 계열에 한정한다. staged/unstaged/untracked 차이 및 제외 정책을 명확히 설명하고, 추적되지 않은 파일 내용은 지원 범위와 보안 정책에 따라 처리한다.
4. commit/pr 각각 실제 AI REST API 초안 출력이 목표. API Key는 환경변수만 사용. CLI 옵션 -model, -temperature, -max-tokens, -safe-mode 제공. 실행당 1회 호출 권장, 최대 1~2회 권장. 출력 검증 방식은 후처리 또는 제한적 재생성 중 택하고 이유를 기록.
5. 커밋/PR 초안은 사람이 검토 후 적용. 앱에 git push 또는 GitHub PR 자동 등록 기능을 구현하지 않는다. 보너스 실제 PR은 사람이 승인·작성하는 별도 작업이다.
6. 무료·기존 승인 자원과 Mock 우선. ChatGPT Pro/Codex 통신은 Python REST API 실제 실행의 증거가 아니다. 제공자 모델의 지원 파라미터, 인증, 사용량·과금 정책을 확인하고 신규 과금 요청은 별도 승인 전 실행 금지. 실제 API 검증이 불가하면 BLOCKED로 남긴다.
7. 공개 저장소에 키, 토큰, 개인 로컬 경로, 비공개 Drive 링크, 재배포 권한 없는 원본, 민감한 로그를 넣지 않는다. 실습·보안 비교에는 합성 데이터만 사용한다.
8. 공식 평가와 내부 준비 상태, 계획과 실제 결과, Mock과 실제 API, AI Team 작업 완료와 학습자 이해도를 구분한다. 증거 없이는 PASS/COMPLETED 금지.
9. 작업 상태: NOT_STARTED, READY, IN_PROGRESS, REVIEW, PASS, FAIL, BLOCKED, UNKNOWN, COMPLETED. 실패·차단 원인, 다음 조치, 독립 검증 결과를 원장에 기록한다.

## 전체 목차 및 전문팀 안내

상세 본문은 부별 문서가 기준이다. 전체 40장의 번호 및 제목과 13개 전문팀 책임자는 그대로 유지한다. 장별 주담당·협업 담당·산출물의 상세 배정은 [제12부 제37장](master-plan/PART_12_MANAGEMENT.md)에만 관리한다.

| 부 | 상세 문서 | 담당 장 | 전문팀 | 책임 역할 |
|---|---|---|---|---|
| 01 | [미션 분석 및 프로젝트 기획](master-plan/PART_01_PLANNING.md) | 1~3 | TEAM01 | M00 |
| 02 | [개발 환경 구축 및 시스템 설계](master-plan/PART_02_ARCHITECTURE.md) | 4~6 | TEAM02 | A02 |
| 03 | [핵심 기능 개발 및 구현](master-plan/PART_03_DEVELOPMENT.md) | 7~12 | TEAM03 | A03 |
| 04 | [AI 보안 및 시스템 신뢰성](master-plan/PART_04_SECURITY.md) | 13~14 | TEAM04 | A07 |
| 05 | [소프트웨어 테스트 및 AI 품질 평가](master-plan/PART_05_TESTING.md) | 15~17 | TEAM05 | A08 |
| 06 | [GitHub 및 기술 문서화](master-plan/PART_06_DOCUMENTATION.md) | 18~20 | TEAM06 | A10 |
| 07 | [공식 선택 보너스 과제](master-plan/PART_07_BONUS.md) | 21~23 | TEAM07 | A03 |
| 08 | [체계적인 학습 교재 및 교육과정](master-plan/PART_08_LEARNING.md) | 24~26 | TEAM08 | A13 |
| 09 | [학습 및 발표 슬라이드·스크립트](master-plan/PART_09_PRESENTATION.md) | 27~29 | TEAM09 | A15 |
| 10 | [공식 평가 대응 및 모의 평가](master-plan/PART_10_ASSESSMENT.md) | 30~32 | TEAM10 | A11 |
| 11 | [증빙 및 최종 결과물](master-plan/PART_11_DELIVERABLES.md) | 33~35 | TEAM11 | A09 |
| 12 | [단계별 개발·학습·품질 관리](master-plan/PART_12_MANAGEMENT.md) | 36~38 | TEAM12 | M00 |
| 13 | [독립 검증 및 공식 평가](master-plan/PART_13_FINAL_REVIEW.md) | 39~40 | TEAM13 | A12·A11 |

### 전체 40장 목차

**[제1부. 미션 분석 및 프로젝트 기획](master-plan/PART_01_PLANNING.md)**

- 제1장. 공식 미션 분석
- 제2장. 프로젝트 기획 및 범위
- 제3장. AI Team 조직 및 협업

**[제2부. 개발 환경 구축 및 시스템 설계](master-plan/PART_02_ARCHITECTURE.md)**

- 제4장. 개발 환경 구축
- 제5장. 소프트웨어 아키텍처
- 제6장. CLI 설계

**[제3부. 핵심 기능 개발 및 구현](master-plan/PART_03_DEVELOPMENT.md)**

- 제7장. Git 변경사항 수집
- 제8장. AI API 연동
- 제9장. 프롬프트 엔지니어링
- 제10장. 커밋 메시지 자동 생성
- 제11장. PR 자동 생성
- 제12장. 출력 검증 및 후처리

**[제4부. AI 보안 및 시스템 신뢰성](master-plan/PART_04_SECURITY.md)**

- 제13장. 보안·민감정보
- 제14장. 오류 처리·안정성

**[제5부. 소프트웨어 테스트 및 AI 품질 평가](master-plan/PART_05_TESTING.md)**

- 제15장. 시험 체계
- 제16장. 내부 필수 시험
- 제17장. AI 파라미터 비교 실험

**[제6부. GitHub 및 기술 문서화](master-plan/PART_06_DOCUMENTATION.md)**

- 제18장. GitHub 관리
- 제19장. 프로젝트 구조 및 산출물
- 제20장. README

**[제7부. 공식 선택 보너스 과제](master-plan/PART_07_BONUS.md)**

- 제21장. B01 실제 저장소 적용
- 제22장. B02 팀 컨벤션 사용자 정의
- 제23장. B03 안전 모드 고도화

**[제8부. 체계적인 학습 교재 및 교육과정](master-plan/PART_08_LEARNING.md)**

- 제24장. 이론 학습 교재
- 제25장. 따라하기 실습 교재
- 제26장. 소스 코드 분석

**[제9부. 학습 및 발표 슬라이드·스크립트](master-plan/PART_09_PRESENTATION.md)**

- 제27장. 학습용 PPTX 100장
- 제28장. 평가 발표용 PPTX 20장 (15분 가정)
- 제29장. 발표자 노트·발표 스크립트

**[제10부. 공식 평가 대응 및 모의 평가](master-plan/PART_10_ASSESSMENT.md)**

- 제30장. 공식 평가 18개
- 제31장. 평가 문제집 170문항
- 제32장. 발표 연습·모의 평가

**[제11부. 증빙 및 최종 결과물](master-plan/PART_11_DELIVERABLES.md)**

- 제33장. 개발·시험 증빙
- 제34장. 최종 보고서
- 제35장. 최종 제출 패키지

**[제12부. 단계별 개발·학습·품질 관리](master-plan/PART_12_MANAGEMENT.md)**

- 제36장. 수행 로드맵 (14 Phase)
- 제37장. 역할별 작업 및 인수인계
- 제38장. 종합 품질관리

**[제13부. 독립 검증 및 공식 평가](master-plan/PART_13_FINAL_REVIEW.md)**

- 제39장. A12 독립 검증
- 제40장. 공식 평가 및 미션 종료

## 전체 로드맵 요약 (14 Phase)

| 단계 | 수행 범위 | 상세 기준 |
|---|---|---|
| P00 | 미션 분석 및 기획 | [제1부](master-plan/PART_01_PLANNING.md) |
| P01~P02 | 환경 및 시스템 설계 | [제2부](master-plan/PART_02_ARCHITECTURE.md) |
| P03~P06 | 핵심 개발 | [제3부](master-plan/PART_03_DEVELOPMENT.md) |
| P07 | 보안·출력 검증 | [제4부](master-plan/PART_04_SECURITY.md) |
| P08~P09 | 시험·파라미터 실험 | [제5부](master-plan/PART_05_TESTING.md) |
| P10 | GitHub·README 및 보너스 3개 하위 작업 | [제6부](master-plan/PART_06_DOCUMENTATION.md), [제7부](master-plan/PART_07_BONUS.md) |
| P11 | 학습 교재·코드 학습·학습용 PPTX | [제8부](master-plan/PART_08_LEARNING.md), [제9부](master-plan/PART_09_PRESENTATION.md) |
| P12 | 발표용 PPTX·내장 노트·문제집·모의 평가 | [제9부](master-plan/PART_09_PRESENTATION.md), [제10부](master-plan/PART_10_ASSESSMENT.md) |
| P13 | 증빙·독립 검증·제출 준비 | [제11부](master-plan/PART_11_DELIVERABLES.md), [제13부](master-plan/PART_13_FINAL_REVIEW.md) |

단계별 시간·책임자·산출물·8개 완료 관문은 [제12부 제36~38장](master-plan/PART_12_MANAGEMENT.md)을 기준으로 한다. 공식 평가 결과는 제13부에서 별도로 기록한다.

## 선택적 컨텍스트 로딩 및 하네스 운영

- 프롬프트 엔지니어링(Prompt Engineering): 담당 장의 요구사항·작업 범위·출력 형식·완료 기준을 명시한다. 세부 설계는 [제3부 제9장](master-plan/PART_03_DEVELOPMENT.md)을 따른다.
- 컨텍스트 엔지니어링(Context Engineering): M00은 담당 전문팀에 이 문서, 배정된 부별 문서, 관련 코드·시험·필요한 의존 자료만 전달한다. 전체 13개 부를 매번 읽지 않는다. 민감정보를 제외하고 기존 원장·실행 증빙을 재사용한다.
- 하네스 엔지니어링(Harness Engineering): 기존 Codex·MCP·GitHub와 작업 원장, 승인 범위, 실행 상태, 시험·A12 독립 검증 및 종료 조건을 활용한다. 별도 실행기 또는 관리 시스템 개발은 범위에 포함하지 않는다. 문서 분할은 운영 설계 개선이며 실행 하네스가 구현·검증되었다는 의미는 아니다.
- 전문팀은 [제12부 제37장](master-plan/PART_12_MANAGEMENT.md)의 배정표로 주담당·협업·산출물을 확인하고, [TRACEABILITY.md](TRACEABILITY.md)의 관련 평가 ID만 참조한다. M00은 공통 정책과 단계별 인수인계를 관리한다.
- 공통 정책은 이 문서, 세부 요구사항·시험·평가 상태는 TRACEABILITY.md, 장별 상세 수행 계획은 각 부별 문서, 전체 책임 배정 및 실행 관리 세부 규칙은 제12부를 단일 기준으로 한다.
- 변경이 없는 기존 PASS 증거를 반복 검증하지 않는다. 차단이나 실패가 발생하면 해당 항목 및 변경 영향 범위만 재시험하고, 정해진 조건을 만족하면 종료한다.

## 완료 및 범위 동결

36종 목표 산출물: 요구 분석서, 기획서, 아키텍처, 상세 설계, Python 코드, 테스트 코드, GitHub, README, 보안 보고서, 실험 보고서, 시험 보고서, 이론 교재, 18개 실습 교재, 코드 해설, 용어 사전, 학습 PPTX 100장, 발표 PPTX 20장, 학습 노트 100개, 발표 노트 20개, 5/10/15/30분 각 대본 4종, 시연 대본, 시각 자료, 문제 170개, 답안·해설, 예상 Q&A, 모의 평가 3회, RTM, 실행 증빙, 작업 원장, 최종 보고서, A12 보고서, 제출 패키지, 실제 공식 평가 기록.
상세 상태 및 추적표는 [TRACEABILITY.md](TRACEABILITY.md)에서 관리한다. 필수 요구와 실제 공식 평가, 내부 학습·발표 목표, 선택 보너스를 구분한다. V1.1 이후 수량 확대 및 시스템 확장은 별도 사용자 요청 없이 하지 않는다.
