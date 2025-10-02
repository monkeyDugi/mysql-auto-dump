# MySQL Auto Dump

개발 서버의 MySQL 데이터베이스를 로컬로 자동 덤프하는 Shell Script 기반 도구입니다.

## 특징

- 🚀 간단한 명령어 하나로 개발 DB를 로컬로 복제
- 🔄 기존 로컬 스키마 자동 삭제 후 재생성
- 🎨 색상 있는 터미널 UI로 진행 상황 표시
- 📦 모듈화된 Shell Script 구조
- 🐳 Docker Compose로 로컬 MySQL 관리

## 사전 준비사항

### 1. 필수 프로그램 설치
```bash
# MySQLWorkbench 설치 (mysqldump 명령어 포함)
brew install --cask mysqlworkbench

# Docker 설치 (이미 설치되어 있다면 생략)
brew install --cask docker
```

### 2. 로컬 MySQL 실행
```bash
# Docker Compose로 MySQL 실행
docker compose up -d

# 실행 확인
docker compose ps
```

##### MySQL 완전 초기화
로컬 MySQL을 완전히 초기화하고 싶다면:
```bash
# MySQL 컨테이너와 볼륨 완전 삭제
docker compose down -v

# 다시 실행
docker compose up -d
```

### 4. 개발 서버 연결 정보 준비
개발 서버의 MySQL 연결 정보를 미리 준비해두세요:
- 호스트명
- 포트번호
- 사용자명
- 비밀번호

## 사용법

### 기본 사용법
```bash
# 기본 명령어 구조
./auto-dump -s 스키마명 -H 호스트 -u 사용자명 -p 비밀번호

# 예시
./auto-dump -s user_service -H dev-server.com -u dev_user -p mypass
./auto-dump -s product_db -H 192.168.1.100 -P 3307 -u admin -p secret
```

### 파라미터 설명
- `-s, --schema`: 덤프할 스키마명 (필수)
- `-H, --host`: 개발 서버 호스트명 (필수)
- `-P, --port`: 개발 서버 포트번호 (기본값: 3306)
- `-u, --user`: 개발 서버 사용자명 (필수)
- `-p, --password`: 개발 서버 비밀번호 (필수)
- `-h, --help`: 도움말 출력

### 실행 과정
1. **환경 검증**: mysqldump, mysql, docker 명령어 확인
2. **연결 테스트**: 원본 DB와 로컬 DB 연결 확인
3. **스키마 준비**: 로컬 DB의 기존 스키마 삭제 → 새로 생성 → 권한 부여
4. **데이터 덤프**: Docker 컨테이너를 통해 mysqldump 실행 → `dumps/스키마명_날짜_시간.sql` 파일 생성
5. **데이터 복원**: 생성된 SQL 파일을 로컬 DB에 실행하여 데이터 삽입
6. **완료 알림**: 색상 있는 터미널 UI로 진행상황 표시

### 덤프 파일 관리
- **저장 위치**: `./dumps/` 디렉토리
- **파일명 규칙**: `{스키마명}_{YYYYMMDD}_{HHMMSS}.sql`
- **예시**: `user_service_20240830_143022.sql`
- **용도**: 수동 검토, 재사용, 문제 발생시 디버깅

## 터미널 UI

실행 중에는 다음과 같은 정보가 색상과 함께 표시됩니다:
- 🗄️ 헤더 및 버전 정보
- 📋 현재 진행 단계
- ✅ 성공 메시지 (녹색)
- ❌ 에러 메시지 (빨간색)
- ⚠️ 경고 메시지 (노란색)
- ℹ️ 정보 메시지 (청록색)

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
mysql -h 127.0.0.1 -P 3312 -u wooriga_dev -p1234 user_service < dumps/user_service_20240830_143022.sql
```