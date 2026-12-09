## 개발자 정보

- 학번: 2604110118
- 이름: 최예은


# SecWatch
Flask 기반 교육용 보안 로그 모니터링 시뮬레이션. 실제 공격 탐지 및 차단 기능은 제공하지 않습니다.

## 실행 (Windows PowerShell)
```
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```
브라우저에서 http://127.0.0.1:5000 접속.

## 입출력
- 입력: IP, 사용자, 이벤트 유형, 설명, 생성 건수, 검색어, 위험도.
- 출력: 로그 표, 상세 화면, 건수 카드, 분 단위 차트, 처리 메시지.
- GET: 조회/검색/상세/API. POST: 등록/가상 로그 생성. 처리 후 redirect.
- Python에서 위험도 분류와 집계, Jinja에서 표시, JavaScript에서 3초 주기 조회.
- SQLite 파일은 실행 시 자동 생성. 가상 IP는 문서 예시용 192.0.2.0/24 사용.
- 분류 기준 화면은 읽기 전용. 운영 환경용 인증, CSRF 보호 등은 미구현.
