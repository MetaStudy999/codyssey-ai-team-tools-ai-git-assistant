# B3-2 마스터플랜 — 제11부

[전체 목차 및 공통 운영 원칙](../MASTER_PLAN.md) · [요구사항·평가 추적표](../TRACEABILITY.md)

담당 전문팀: TEAM11 · 책임 역할: A09 · 담당 장: 33~35장

작업 시 전체 목차, 공통 운영 원칙, 담당 장과 필요한 의존 자료만 읽는다. 실제 결과는 기존 작업 원장 및 추적표에 기록한다. 이 문서는 수행 계획이며 실제 실행 완료의 증거가 아니다.

## 제11부. 증빙 및 최종 결과물

### 제33장. 개발·시험 증빙
33.1 환경; 33.2 통신; 33.3 status; 33.4 diff; 33.5 실제 API; 33.6 커밋; 33.7 PR; 33.8 키 누락; 33.9 변경 없음; 33.10 네트워크; 33.11 실험; 33.12 보안; 33.13 단위; 33.14 통합; 33.15 회귀; 33.16 GitHub; 33.17 README 재현; 33.18 PPTX·노트; 33.19 모의 평가; 33.20 SHA-256 무결성. 승인 범위와 기밀 제거 여부를 확인한다.

### 제34장. 최종 보고서
34.1 표지; 34.2 목차; 34.3 요약; 34.4 배경; 34.5 요구사항; 34.6 이론; 34.7 환경; 34.8 AI Team; 34.9 아키텍처; 34.10 구현; 34.11 API; 34.12 프롬프트; 34.13 실험; 34.14 시험; 34.15 보안; 34.16 문제 해결; 34.17 학습·발표·보너스; 34.18 학습 성과; 34.19 평가; 34.20 한계; 34.21 결론; 34.22 출처; 34.23 부록·링크.

### 제35장. 최종 제출 패키지
35.1 제안 디렉터리 및 파일; 35.2 지정 Drive 자료 분류; 35.3 공개/비공개 구분. 기존 폴더가 있으면 재사용한다. 아래는 목표이며 현재 존재한다는 뜻이 아니다.

- 루트: main.py, README.md, requirements.txt, .env.example, .gitignore
- src/: git_collector.py, ai_client.py, prompt_builder.py, commit_generator.py, pr_generator.py, output_validator.py, security.py
- tests/: Git, AI, prompt, output, security, integration 시험
- docs/: MASTER_PLAN.md, TRACEABILITY.md, REQUIREMENTS.md, ARCHITECTURE.md, DESIGN.md, SECURITY.md, EXPERIMENT.md, TEST_REPORT.md, PROGRESS.md, FINAL_REPORT.md
- learning/: THEORY_BOOK.md, LAB_GUIDE.md, SOURCE_CODE_GUIDE.md, TERMINOLOGY.md, LEARNING_CHECKLIST.md
- presentation/: B3-2_LEARNING_100.pptx, B3-2_EVALUATION_20.pptx, B3-2_LEARNING_SCRIPT.md, B3-2_PRESENTATION_05MIN.md, B3-2_PRESENTATION_10MIN.md, B3-2_PRESENTATION_15MIN.md, B3-2_PRESENTATION_30MIN.md, B3-2_DEMO_SCRIPT.md, B3-2_EXPECTED_QA.md, SLIDE_EVALUATION_MATRIX.md, visuals/
- assessment/: QUESTION_BANK_170.md, ANSWERS.md, MOCK_ASSESSMENT_01.md~03.md, EVALUATION_CHECKLIST.md
- evidence/: logs/, screenshots/, outputs/, experiments/, test_results/, manifest.json (정제된 자료만 공개)
- ai-team/: TEAM_ROLES.md, TASK_LEDGER.md, WORKFLOW.md, HANDOFF.md, INDEPENDENT_REVIEW.md
- submission/: SUBMISSION_CHECKLIST.md, SUBMISSION_LINKS.md, FINAL_ACCEPTANCE.md
- Drive 분류: 00_MISSION, 01_PLANNING, 02_DESIGN, 03_DEVELOPMENT, 04_TEST, 05_LEARNING, 06_PRESENTATION, 07_SCRIPT, 08_VISUALS, 09_ASSESSMENT, 10_FINAL_REPORT, 11_SUBMISSION. 공식 원본, 민감 증빙 및 필요 시 PDF 교재는 권한 확인 후 별도 보관.

