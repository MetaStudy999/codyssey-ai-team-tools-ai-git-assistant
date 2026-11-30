# 제출 패키지 점검표

대상은 기존 B3-2 프로젝트다. ZIP에는 소스, 내부 시험, 문서, 교재, 발표 자료, 문제집, 정제된 증빙을 담는다. 증빙 명세의 경로는 ZIP 루트에서 해석된다. [증빙 SHA-256](../evidence/manifest.json) · [최종 보고서](../docs/FINAL_REPORT.md)

| 점검 | 상태와 증거 |
|---|---|
| 소스, README, Python 명령 재현 | 확인 · [README](../README.md) · [A12 기술 검토](../ai-team/INDEPENDENT_REVIEW.md) |
| 내부 시험과 보너스 근거 | 확인 · [시험 보고서](../docs/TEST_REPORT.md) |
| 학습 100장, 발표 20장, 노트 120개 | P13 보완본의 파일 구조와 학습·15분 대본 대조 · [A12 검토](../ai-team/INDEPENDENT_REVIEW.md) |
| 질문·정답 170쌍, 18개 실습 | 자료 확인 · [평가 문제집](../assessment/QUESTION_BANK_170.md) · [실습서](../learning/LAB_GUIDE.md) |
| 원래 소스의 공개 반영 | GitHub `main` 반영 이력 확인. [GitHub 반영 커밋 `db30320`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-git-assistant/commit/db303206cecaa7d1681bbe4fad913e25756de1a0) |
| P13 AI 사전평가 보완본 | `p13-preassessment-2026-11-30`. ZIP의 각 파일과 SHA-256을 증빙 명세로 확인한다. 기초 시험 및 P12 검증 로그는 당시 결과이며, 보완 전 ZIP과 명세는 기준 커밋 `2de0a0e`에서 확인할 수 있다. [증빙 명세](../evidence/manifest.json) |
| 학습자 실제 API 실행·발표자 보기 | 키·실행 승인 및 사용자 환경 확인 대기 |
| 실제 평가 요청과 채점 | 제출 승인과 평가자 기록 대기 |

공개 대상은 정제된 제출 ZIP 내용이다. 공식 원본, 실인증값, 개인 정보, 미승인 원본 로그는 지정 비공개 보관소에서 관리한다. 승인 후 제출할 커밋과 평가자가 접근할 경로를 확정해 [공식 평가 준비표](../assessment/EVALUATION_CHECKLIST.md)에 기록한다.
