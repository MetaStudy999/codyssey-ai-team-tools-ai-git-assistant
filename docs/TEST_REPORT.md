# 내부 시험 보고서

P08 · TEAM05/A08 · Ubuntu 24.04.5, Python 3.12.3, Git 2.43.0. `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` 실행 결과 **20개 성공, 실패 0, 종료 0**. T18의 송신 JSON과 stdout 마스크를 각각 검사하도록 보강한 후 해당 시험을 다시 실행했다. [전체 실행 로그](../evidence/logs/p08-unittest.txt) · [T18 재시험](../evidence/logs/p08-t18-targeted.txt)

| 구간 | 사용 방법 | 확인 결과 |
|---|---|---|
| T01~T05 | 실제 CLI 및 임시 Git 저장소 | 도움말·옵션, 작업 트리 루트, 상태·diff, 변경 없음에서 요청 미호출 |
| T06~T08 | 환경변수 제어 및 HTTP Mock | 키 누락, 인증 오류 원인과 키 미출력, 연결·타임아웃 |
| T09~T14 | 실제 변경과 고정 Mock 초안 | 커밋·PR, 50/72/80자 경계, 세 헤더와 각 불릿 |
| T15~T17 | 전송 JSON 검사 | EXP01~06 온도·토큰과 모델 ID 매핑, 모델 미지원 오류 처리 |
| T18~T19 | 합성 데이터, HTTP Mock | 안전 모드, 저장소 문구의 메시지 역할 격리, 제어문자 거부, 요청 1회 |
| T20 | 실제 Git 작업 트리·로컬 bare 원격, HTTP Mock | 커밋·PR 종단 간 및 로컬 HEAD·인덱스와 원격 refs 미변경 |

T15~T17과 T20의 실제 제공자 구간은 BLOCKED다. 키와 승인 확보 후 [실험 조건](EXPERIMENT.md)을 수행한다. [시험 코드](../tests/test_assistant.py) · [공식 항목 추적표](TRACEABILITY.md)

P10 안전 모드 ON/OFF는 같은 합성 Git 작업 트리에서 외부 HTTP 없이 비교했다. OFF는 12경로, 13구획, 403줄, 7,418자이고 ON은 10경로, 7구획, 200줄, 3,643자였다. 활성 키는 두 출력 모두에 없었고 합성 이메일·토큰·비밀번호 대입 값은 ON에서 마스킹되었다. [B03 비교 로그](../evidence/logs/p10-b03.txt)

컨벤션 옵션의 적용 전후에는 같은 Git 사용자 컨텍스트 해시를 확인했다. 고정 Mock 응답을 사용한 규약 시험 3개와 직접 영향이 있는 T01/T09/T11/T20 회귀 4개가 성공했다. [B02 시험](../tests/test_convention.py) · [전후 비교 로그](../evidence/logs/p10-b02.txt)
