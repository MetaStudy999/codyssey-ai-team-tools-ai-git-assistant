# B3-2 라이브 시연 및 대체 기록

평가 발표 14번 슬라이드, 150초. 합성 Git과 HTTP Mock 경계를 시작 때 알린다.

| 초 | 진행 | 확인 |
|---:|---|---|
| 0–20 | README와 명령을 연다 | Python 환경과 저장소 소스 위치 |
| 20–60 | T20 실행 | 실제 로컬 Git을 준비하고 커밋·PR 경로를 실행 |
| 60–110 | p10-b02 stdout을 연다 | 커밋 제목, PR 제목, 필수 헤더·불릿, T20의 미변경 검증 |
| 110–140 | T05·T06 로그를 가리킨다 | 변경 없음 0, 키 없음 1, 둘 다 호출 없음 |
| 140–150 | 범위를 요약한다 | 실제 모델·외부 원격 사용은 별도 |

~~~bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v -k T20
~~~

시험 성공은 stdout의 초안 형식, 로컬 HEAD, cached diff, 임시 bare 원격 refs를 대조한 결과다. 수동으로 녹화하지 않았으므로 대체 화면에서는 아래 실행 기록을 연다. 오류가 나면 `git --version`, `python --version`, 경로를 확인한다. 사용자 인증이 필요한 실제 API 실습은 학습자 승인과 사용량 한도 확인 뒤 별도로 진행한다.

- [T01~T20 실제 내부 실행 기록](../evidence/logs/p08-unittest.txt)
- [기록된 커밋 및 PR의 Mock stdout](../evidence/logs/p10-b02.txt)
- [합성 전송 ON/OFF](../evidence/logs/p10-b03.txt)
