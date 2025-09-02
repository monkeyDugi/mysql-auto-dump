# MySQL Auto Dump 사용법

## 개요
개발 데이터베이스를 로컬 MySQL로 자동으로 덤프해주는 도구입니다.

## 사전 준비사항

### 1. 필수 프로그램 설치
```bash
# Python 3.8+ 설치 (보통 macOS에 기본 설치되어 있음)
python3 --version  # 버전 확인
# 없다면: brew install python3

# MySQLWorkbench 설치 (mysqldump 명령어 포함)
brew install --cask mysqlworkbench

# Docker 설치 (이미 설치되어 있다면 생략)
brew install docker
```

### 2. 환경변수 설정 (중요!)
트리거/뷰 DEFINER 문제 해결을 위해 개발 DB와 동일한 계정을 사용하세요:

```bash
# 환경변수 설정 (개발 DB 계정과 동일하게!)
export LOCAL_DB_USER=your_dev_user     # 개발 DB 사용자명
export LOCAL_DB_PASSWORD=your_password # 원하는 로컬 비밀번호
export LOCAL_DB_PORT=3312              # 원하는 로컬 포트 (기본값: 3312)

# 영구 설정하려면 shell 설정 파일에 추가
echo "export LOCAL_DB_USER=your_dev_user" >> ~/.zshrc
echo "export LOCAL_DB_PASSWORD=your_password" >> ~/.zshrc
echo "export LOCAL_DB_PORT=3312" >> ~/.zshrc
source ~/.zshrc
```

**환경변수를 설정하는 이유:**
- 트리거/뷰의 DEFINER가 개발 DB 계정으로 설정되어 있기 때문
- docker-compose.yml과 auto-dump 스크립트가 동일한 계정 사용
- 사용자명/비밀번호를 한 곳에서만 관리

### 3. 로컬 MySQL 실행
```bash
# 환경변수 설정 후 실행 (중요!)
docker compose up -d

# 실행 확인
docker compose ps
```

**MySQL 완전 초기화**
로컬 MySQL을 완전히 초기화하고 싶다면:
```bash
# MySQL 컨테이너와 볼륨 완전 삭제
docker compose down -v

# 환경변수가 설정된 상태에서 다시 실행
docker compose up -d
```

### 4. 개발 서버 연결 정보 준비
개발 서버의 MySQL 연결 정보를 미리 준비해두세요:
- 호스트명 (예: dev-mysql.company.com)
- 포트번호 (보통 3306)
- 사용자명
- 비밀번호

## 프로그램 설치

### Python 패키지로 설치
```bash
# 프로젝트 디렉토리에서 실행
python3 -m pip install -e .

# 또는 pip3가 있다면
pip3 install -e .
```

**설치 원리:**
- Python `setuptools`의 `entry_points` 기능으로 전역 명령어 생성
- `setup.py`에서 `'auto-dump=auto_dump.main:main'`로 정의됨
- 설치 위치: `/usr/local/bin/auto-dump` 또는 `~/.local/bin/auto-dump`
- 해당 디렉토리는 이미 시스템 PATH에 포함되어 있어 바로 사용 가능

**⚠️ 만약 `auto-dump` 명령어를 찾을 수 없다면:**
```bash
# 1. 명령어 존재 확인
which auto-dump

# 2. Python 설치 경로 확인 (보통 여기 설치됨)
ls /Users/$(whoami)/Library/Python/*/bin/auto-dump

# 3. 재설치 시도
python3 -m pip uninstall mysql-auto-dump
python3 -m pip install -e .

# 4. 직접 실행 (마지막 방법)
python3 -m auto_dump.main -s schema_name
```

## 사용법

### 기본 사용법
```bash
# 기본 명령어 구조
auto-dump -s 스키마명 -H 호스트 -u 사용자명 -p 비밀번호

# 예시
auto-dump -s user_service -H dev-server.com -u dev_user -p mypass
auto-dump -s product_db -H 192.168.1.100 -P 3307 -u admin -p secret
```

### 파라미터 설명
- `-s, --schema`: 덤프할 스키마명 (필수)
- `-H, --host`: 개발 서버 호스트명 (필수) 
- `-P, --port`: 개발 서버 포트번호 (기본값: 3306)
- `-u, --user`: 개발 서버 사용자명 (필수)
- `-p, --password`: 개발 서버 비밀번호 (필수)
- `-v, --verbose`: 상세 로그 출력 (선택)

### 실행 과정
1. **파라미터 확인**: 명령줄에서 전달받은 DB 연결정보 검증
2. **연결 테스트**: 원본 DB와 로컬 DB 연결 확인
3. **기존 데이터 삭제**: 로컬 DB의 해당 스키마 전체 삭제
4. **스키마 생성**: 새로운 빈 스키마 생성
5. **데이터 덤프**: mysqldump로 원본 DB에서 데이터 추출 → `dumps/스키마명_날짜_시간.sql` 파일 생성
6. **데이터 복원**: 생성된 SQL 파일을 로컬 DB에 실행하여 데이터 삽입
7. **완료 알림**: 터미널 UI로 진행상황 표시

### 덤프 파일 관리
- **저장 위치**: `./dumps/` 디렉토리
- **파일명 규칙**: `{스키마명}_{YYYYMMDD}_{HHMMSS}.sql`
- **예시**: `user_service_20240830_143022.sql`
- **용도**: 수동 검토, 재사용, 문제 발생시 디버깅

## 터미널 UI 설명
실행 중에는 다음과 같은 정보가 표시됩니다:
- 현재 진행 단계
- 덤프 진행률 (%)
- 처리 중인 테이블명
- 소요 시간
- 에러 메시지 (발생시)

### 덤프 파일 관리 상세

#### 자동 생성되는 파일들
```bash
dumps/
├── user_service_20240830_143022.sql    # 오늘 14:30에 덤프한 user_service
├── product_db_20240830_150315.sql      # 오늘 15:03에 덤프한 product_db
└── user_service_20240829_091245.sql    # 어제 덤프한 user_service (이전 버전)
```

#### 파일 관리 팁
- **용량 관리**: 큰 스키마는 파일이 수 GB가 될 수 있음
- **정리**: 오래된 덤프 파일은 수동으로 삭제 필요
- **백업**: 중요한 덤프는 별도 백업 고려
- **재사용**: 같은 덤프 파일을 여러 번 실행 가능

#### 수동으로 덤프 파일 실행하기
```bash
# 특정 덤프 파일을 직접 로컬 DB에 실행
mysql -h localhost -P 3312 -u root -p1234 user_service < dumps/user_service_20240830_143022.sql
```

## 주의사항

⚠️ **중요**: 이 도구는 로컬 DB의 기존 데이터를 완전히 삭제합니다.
- 반드시 로컬 개발용 DB에서만 사용하세요
- 운영 데이터베이스에는 절대 사용하지 마세요

## 보안 주의사항

⚠️ **중요**: 개발 서버 연결 정보는 파일로 저장하지 않고 실행 시마다 파라미터로 입력받습니다.
- 비밀번호가 터미널 히스토리에 남을 수 있으니 주의하세요
- 공유 서버에서 사용할 때는 `ps` 명령어로 다른 사용자가 비밀번호를 볼 수 있습니다
- 스크립트에서 사용할 때는 환경변수나 보안 저장소 활용을 권장합니다

## 기술 정보

### 사용 기술
- **언어**: Python 3.8+
- **터미널 UI**: Rich 라이브러리
- **MySQL 연동**: PyMySQL
- **덤프 도구**: mysqldump (MySQL Workbench 포함)

### 프로젝트 구조
```
mysql-auto-dump/
├── auto_dump/           # Python 패키지
│   ├── __init__.py     
│   ├── main.py         # CLI 진입점
│   ├── dumper.py       # 덤프 로직
│   └── ui.py           # 터미널 UI
├── setup.py            # 패키지 설정
├── dumps/               # 덤프 파일 저장소
├── docker-compose.yml  # 로컬 MySQL
└── USAGE.md           # 이 파일
```