# codyssey-ai-team-tools-ai-git-assistant

## B3-2 — AI Git Assistant

Git 변경사항을 수집하고 인공지능 응용 프로그램 인터페이스(AI API)를 호출하여 커밋 메시지와 풀 리퀘스트(Pull Request, PR) 초안을 터미널에 출력하는 Python 명령줄 인터페이스(CLI) 미션입니다.

**현재 상태: 기획 기준 반영. 구현 및 실제 API 검증 미확인.**

- [통합 마스터플랜 V1.1 — 13부 40장](docs/MASTER_PLAN.md)
- [요구사항 추적 매트릭스(RTM) 및 평가 관리표](docs/TRACEABILITY.md)

## 수행 범위

- Python 3.10 이상, Git status/diff, AI REST API, 프롬프트 설계, 커밋 및 PR 초안 생성, 출력 형식 검증, 안전 모드, 오류 처리.
- 공식 필수 평가 18개 및 보너스 과제 3개.
- 학습용 슬라이드 100장, 평가 발표용 슬라이드 20장, 전체 120장에 발표자 노트(Speaker Notes) 내장, 학습·평가 문제 170문항.
- 14개 수행 단계와 AI Team 18개 논리적 역할을 유지하며 불필요한 확장을 하지 않습니다.
- 실제 API 호출과 Mock 시험을 구분하고 별도 승인 없이 신규 유료 서비스 또는 과금 요청을 하지 않습니다.
- 공식 미션은 초안 출력까지입니다. 프로그램 자체에 자동 git push 또는 GitHub PR 등록 기능을 추가하지 않습니다.

## 향후 실행 인터페이스 (계획)

```bash
python main.py --help
python main.py commit
python main.py pr
python main.py commit -temperature 0.2
python main.py pr -max-tokens 500
python main.py pr -safe-mode
```

위 명령은 구현 목표이며 아직 실행 가능한 상태라고 확인된 것은 아닙니다. 설치, 환경변수 설정, 실행 예시 및 시험 결과는 구현 후 실제 증빙에 따라 README를 갱신합니다.

공식 원본 및 비공개 증빙은 지정 Google Drive 폴더에서 별도 관리합니다. 인증정보와 개인 경로는 공개 저장소에 등록하지 않습니다.
