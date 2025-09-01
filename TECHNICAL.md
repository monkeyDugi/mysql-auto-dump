# MySQL Auto Dump - 기술 아키텍처

## 시스템 동작 흐름

### 전체 흐름도
```
사용자 명령어 입력
       ↓
   auto-dump -s schema_name
       ↓
┌──────────────────┐
│ 1. 환경 준비      │
│ - Python 패키지  │
│ - PATH 등록      │
└──────────────────┘
       ↓
┌──────────────────┐
│ 2. 파라미터 파싱  │
│ - 연결 정보 수집  │
│ - source DB 정보 │
└──────────────────┘
       ↓
┌──────────────────┐
│ 3. DB 연결 확인   │
│ - Source DB      │
│ - Local DB       │
└──────────────────┘
       ↓
┌──────────────────┐
│ 4. 로컬 DB 준비   │
│ - 기존 스키마 삭제│
│ - 새 스키마 생성  │
└──────────────────┘
       ↓
┌──────────────────┐
│ 5. 데이터 덤프    │
│ - mysqldump 실행 │
│ - SQL 파일 생성  │
└──────────────────┘
       ↓
┌──────────────────┐
│ 6. 데이터 복원    │
│ - mysql 실행     │
│ - 로컬 DB에 적용 │
└──────────────────┘
       ↓
     완료
```

## 핵심 구성 요소

### 1. Python 패키지 구조와 PATH 등록
```
mysql-auto-dump/
├── setup.py              # python3 -m pip install -e . 실행시 읽어짐
├── auto_dump/            # 실제 Python 코드
│   ├── main.py          # 진입점 (setup.py에서 지정)
│   └── ...
└── dumps/               # 덤프 파일 저장소
```

**명령어 등록 과정 (setuptools entry_points):**
1. `pip install -e .` 실행
2. pip가 현재 디렉토리에서 `setup.py` 파일을 자동으로 찾아서 읽음 (Python 표준 규칙)
3. `setup.py`의 `entry_points` → `console_scripts` 섹션 읽음:
   ```python
   'auto-dump=auto_dump.main:main'  # 명령어명=모듈.함수
   ```
4. setuptools가 자동으로 실행 가능한 스크립트 생성:
   - 위치: `/usr/local/bin/auto-dump` 또는 `~/.local/bin/auto-dump` 
   - 내용: 파이썬 인터프리터가 `auto_dump.main.main()` 함수를 호출하는 래퍼 스크립트
   - 실제로는 파이썬 코드가 실행되는 것
5. 이 디렉토리가 시스템 PATH에 포함되어 있어 전역 명령어로 사용 가능
6. 사용자가 `auto-dump -s schema`를 실행하면 → 래퍼 스크립트 → `auto_dump/main.py`의 `main()` 함수 호출

**중요사항:**
- `auto-dump` 명령어는 결국 파이썬 코드를 실행하는 것
- setuptools가 자동으로 생성하는 래퍼 스크립트를 통해 동작
- 이는 Python 패키징의 표준 방식 (`entry_points` 메커니즘)

### 2. 연결 정보 관리 시스템
**연결 정보 수집 방식:**
- **Source DB**: 명령줄 파라미터로 수집 (--host, --port, --user, --password)
- **Local DB**: docker-compose.yml에서 하드코딩된 정보 사용

**내부 동작:**
```
명령줄 파라미터 파싱 → Source DB 연결정보 생성
docker-compose.yml의 값들을 코드에 하드코딩 → Local DB 연결정보
```

### 3. 데이터베이스 연결 구조
```
Source DB (개발서버)          Local DB (Docker)
      ↓                           ↓
명령줄 파라미터        하드코딩된 정보 사용
- host: dev-server.com      - host: localhost  
- port: 3306                - port: 3312
- user: dev_user            - user: root
- password: dev_pass        - password: 1234
```

## 상세 동작 단계

### 1단계: 명령어 처리
```bash
# 사용자 입력
auto-dump -s user_service

# 시스템 내부
/usr/local/bin/auto-dump → auto_dump/main.py 실행
arguments 파싱: schema_name = "user_service"
```

### 2단계: 파일 시스템 상호작용
**읽어오는 파일:**
- `./docker-compose.yml` (로컬 DB 정보 확인용)

**생성하는 파일:**
- `./dumps/user_service_20240830_143022.sql`

### 3단계: 외부 명령어 실행
**mysqldump 실행:**
```bash
mysqldump \
  --host=dev-server.com \
  --port=3306 \
  --user=dev_user \
  --password=dev_pass \
  --single-transaction \
  --routines \
  --triggers \
  user_service > dumps/user_service_20240830_143022.sql
```

**mysql 실행 (복원):**
```bash
mysql \
  --host=localhost \
  --port=3312 \
  --user=root \
  --password=1234 \
  user_service < dumps/user_service_20240830_143022.sql
```

### 4단계: 진행률 모니터링
- 터미널에 실시간 진행상황 표시
- Rich 라이브러리로 프로그레스바와 스피너 표시
- 덤프 파일 크기를 모니터링하여 진행률 추정

## 시스템 의존성

### 필요한 외부 프로그램
1. **mysqldump**: MySQL Workbench 설치시 함께 설치됨
2. **mysql**: MySQL 클라이언트, Workbench와 함께 설치
3. **Docker**: 로컬 MySQL 컨테이너 실행용

### Python 패키지 의존성
- **PyMySQL**: Python에서 MySQL 연결
- **Rich**: 터미널 UI (프로그레스바, 컬러 출력)
- **argparse**: 명령줄 파라미터 처리
- **subprocess**: 외부 명령어(mysqldump, mysql) 실행

## 데이터 흐름

### 데이터 경로
```
Source DB → mysqldump → SQL 파일 → mysql → Local DB

구체적으로:
dev-server.com:3306/user_service 
    ↓ (mysqldump)
dumps/user_service_20240830_143022.sql
    ↓ (mysql)  
localhost:3312/user_service
```

### 파일 생성 패턴
```
실행 시점: 2024-08-30 14:30:22
스키마명: user_service
생성파일: dumps/user_service_20240830_143022.sql
```

## 보안 및 권한

### 보안 고려사항
- 비밀번호는 메모리에만 저장되며 파일로 저장되지 않음
- 터미널 히스토리에 비밀번호가 남을 수 있음
- `ps` 명령어로 다른 사용자가 비밀번호를 볼 수 있음
- `dumps/*.sql`: 644 (일반적인 읽기 권한)
- 실행파일: 755 (실행 가능)

### 네트워크 연결
- Source DB: 외부 네트워크 (개발서버)
- Local DB: 로컬호스트 (Docker 포트 포워딩)

## 에러 처리 지점

### 주요 실패 포인트
1. **파라미터 누락**: 필수 연결 정보 미입력
2. **Source DB 연결 실패**: 네트워크, 인증 문제  
3. **Local DB 연결 실패**: Docker 컨테이너 미실행
4. **mysqldump 없음**: MySQL Workbench 미설치
5. **권한 부족**: 스키마 생성/삭제 권한 없음
6. **디스크 부족**: 덤프 파일 생성 실패

### 복구 전략
- 각 단계별 연결 테스트 먼저 수행
- 실패시 명확한 에러 메시지와 해결 방법 제시
- 중간 파일 (SQL 덤프) 보존하여 수동 복구 가능