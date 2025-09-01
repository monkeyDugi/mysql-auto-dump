## 프로젝트 정의
### 개요
- 해당 프로젝트는 mysql 데이터베이스를 local로 dump를 자동화하는 프로젝트이다.

### 목적
- 개발자가 개발하는데 있어서 모든 케이스에서 테스트 코드만으로 케이스를 검증할 수 없다.
- 상황에 따라 로컬에서 직접 API를 호출하여 테스트를 해야하는 경우가 있다.
- 테스트를 위해 개발 디비를 직접 만져도 되지만, 개발 디비는 여러 개발자가 공유하는 공간이기 때문에
  실수로 데이터를 날리거나, 잘못된 데이터를 넣을 수 있다. 따라서, 로컬에서 개발 디비와 동일한 환경을 구축하는 것이 필요하다.
- 개발자는 자유롭게 로컬에서 데이터를 망가뜨려도 되고, 필요하면 다시 개발 디비에서 dump를 받아오면 된다.
- 수동으로 dump를 받아오는 것은 번거롭고, 까먹을 수 있기 때문에 자동화가 필요하다.
- 기록해 놓더라도, 그 과정이 번거롭기 때문에 자동화가 필요하다.

### 상세 기능 요구사항
- 로컬 디비에 개발 디비를 auto-dump 명령어를 입력하면 자동으로 dump를 받아온다.
- 로컬 디비에 dump를 받아올 때, 기존 디비를 모두 삭제하고, dump를 받아온다.
- dump 받을 schema를 환경변수로 설정하여 특정 schema만 dump 받을 수 있다.
- schema는 1개만 설정 가능하다. 즉, 여러 schema를 동시에 dump 받을 수 없다.
- schema 설정은 필수이다.
- 사용자는 어떤 schema가 dump 되었는지 모니터링이 되어야 한다.
- 모니터링은 terminal에서 간단한 ui로 확인할 수 있어야 하며, 각 schema의 dump 진행률을 확인할 수 있어야 한다.

### 기술 요구사항
- mysql 데이터베이스를 사용한다.
- 자동화 스크립트는 아직 정해지지 않았다. 가장 쉽게 관리할 수 있는 방법을 선택한다. 파이썬, 쉘 스크립트, 자바스크립트, 자바 등
- 터미널에서 간단한 ui를 구현할 수 있는 방법을 선택한다. (예: curses, blessed 등)
- macOS 환경에서 동작해야 한다.
- 실행 명령어는 `auto-dump -s [schema]`로 한다.
- docker compose로 로컬 mysql 디비를 띄울 수 있도록 제공해야 한다.
- dump가 되면 자동으로 schema를 만들고 해당 schema에 dump받은걸 실행해서 데이터를 넣어야 한다.

#### mysql docker compose 예시
```yaml
version: "3.8"
  mysql-service:
    image: mysql:8.0
    ports:
      - "3312:3306"
    volumes:
      - mysql-data:/var/lib/mysql
    command: --lower_case_table_names=1 --default-authentication-plugin=mysql_native_password
volumes:
  mysql-data:
```

### 사용자 사전 조건
- brew install --cask mysqlworkbench로 mysqldump를 설치해야 한다.
- docker compose 디비를 먼저 실행해야 한다.