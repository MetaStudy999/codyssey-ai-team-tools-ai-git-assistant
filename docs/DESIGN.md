# B3-2 요구 분석 및 상세 설계

프로젝트 루트에서 Git 작업 트리를 읽고, 변경 요약을 커밋 메시지 또는 PR 초안으로 제시한다. Git 변경 수집, 외부 REST 호출, 출력 형식 검증은 [RTM](TRACEABILITY.md)의 R01~R06 및 C01~C02에 연결한다. 사용자 A는 커밋 제목을 복사해 로컬 커밋에 사용한다. 사용자 B는 PR 제목과 본문을 검토한 후 웹에서 직접 작성한다.

```mermaid
flowchart LR
  User[학습자 또는 리뷰어] --> CLI[main.py · CLI]
  Git[(Git 인덱스 및 작업 트리)] --> Collect[Git status 및 diff 수집]
  CLI --> Collect --> Policy[컨텍스트 마스킹 및 범위]
  Policy --> Prompt[커밋 또는 PR 프롬프트]
  Prompt --> REST[JSON · AI REST API]
  REST --> Validate[응답 형식 검증 및 정규화]
  Validate --> User
```

```mermaid
sequenceDiagram
  participant U as 사용자
  participant C as CLI
  participant G as Git 수집부
  participant A as API 클라이언트
  U->>C: commit 또는 pr 및 옵션
  C->>G: 현재 작업 디렉터리
  G-->>C: 상태 목록, staged 패치, unstaged 패치
  alt 변경 없음
    C-->>U: 안내 후 종료 0
  else 변경 있음
    C->>C: 키 확인, 전송 정책 및 프롬프트 구성
    C->>A: 메시지와 생성 옵션, POST 1회
    A-->>C: 생성 텍스트 또는 정제된 오류
    C-->>U: 구조를 확인한 초안 또는 오류
  end
```

| 경계 | 입력 → 출력 | 검증 |
|---|---|---|
| Git | 작업 디렉터리 → 상태·경로·패치 | 실제 임시 Git 작업 트리에서 인덱스, 작업 트리, 미추적 경로 구분 |
| 컨텍스트와 프롬프트 | 수집 결과와 모드 → 시스템 및 사용자 메시지 | 상태·패치·제한 정보를 JSON으로 묶고 파일을 데이터로 취급 |
| REST | 메시지·모델·파라미터 → 응답 텍스트 | `urllib` 전송 경계에서 요청 JSON, 상태 코드 및 예외 확인 |
| 출력 | 응답 텍스트 → 구획된 터미널 초안 | 제목 길이, PR 필수 구획 및 불릿, 제어문자 확인 |

CLI는 `commit`과 `pr`에 `-model`, `-temperature`, `-max-tokens`, `-safe-mode`를 받는다. 온도는 0.0~2.0이며 토큰 수는 양의 정수로 받는다. 기본값은 CLI 도움말에서 확인할 수 있다. 종료 코드 `0`은 유효한 초안 또는 변경 없음, `1`은 실행 실패, `2`는 CLI 입력 오류다. 진단은 stderr에, 검토 가능한 초안은 stdout에 출력한다. 커밋은 제목형으로 구현한다. 형식 오류에서 안전한 정규화만 수행하고 요건을 충족하지 못하면 실패 처리해 1회 호출 예산을 지킨다.

기본 모델은 `gpt-5.4-mini`다. 이 모델의 기본 추론 설정은 `none`이며 CLI의 `-max-tokens`는 REST 요청의 `max_completion_tokens`에 대응한다. `-model`을 변경할 경우 Chat Completions와 `temperature`를 모두 지원하는 모델을 선택한다. 문서상의 지원과 프로젝트 키의 실제 모델 접근은 별도 검증 항목이다. [OpenAI 모델 문서](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [파라미터 호환성](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.4) · [Chat API](https://developers.openai.com/api/reference/resources/chat)

기준 커밋은 문서에 기록하고 작업 트리의 변경 파일과 검증 결과를 진행 원장에서 추적한다. 실행 도구는 기존 Codex, GitHub MCP, `unittest`를 사용한다. 공식 문서에 있는 결과 예시는 형식 참고로 사용하고 실행 증거는 합성 저장소에서 별도로 얻는다.
