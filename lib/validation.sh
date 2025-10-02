#!/bin/bash

# ==================== 환경 검증 함수 ====================

check_requirements() {
    print_step "실행 환경 검증"

    # mysqldump 확인
    if ! command -v mysqldump &> /dev/null; then
        print_error "mysqldump 명령어를 찾을 수 없습니다"
        echo "MySQL Workbench를 설치하세요: brew install --cask mysqlworkbench"
        exit 1
    fi

    # mysql 확인
    if ! command -v mysql &> /dev/null; then
        print_error "mysql 명령어를 찾을 수 없습니다"
        echo "MySQL Workbench를 설치하세요: brew install --cask mysqlworkbench"
        exit 1
    fi

    # dumps 디렉토리 생성
    if [ ! -d "dumps" ]; then
        mkdir -p dumps
        print_success "dumps/ 디렉토리 생성"
    fi

    print_success "환경 검증 완료"
}

test_connections() {
    print_step "데이터베이스 연결 확인"

    # 원본 DB 연결 테스트 (mysqladmin ping 사용)
    if mysqladmin ping \
        --host="$DEV_HOST" \
        --port="$DEV_PORT" \
        --user="$DEV_USER" \
        --password="$DEV_PASSWORD" \
        --protocol=TCP \
        --silent &> /dev/null; then
        print_success "원본 DB 연결 성공 ($4:$DEV_PORT)"
    else
        print_error "원본 DB 연결 실패 ($DEV_HOST:$DEV_PORT)"
        print_info "호스트, 포트, 사용자명, 비밀번호를 확인하세요"
        exit 1
    fi

    # 로컬 DB 연결 테스트
    if mysql \
        --host="$LOCAL_HOST" \
        --port="$LOCAL_PORT" \
        --user="$LOCAL_USER" \
        --password="$LOCAL_PASSWORD" \
        --protocol=TCP \
        -e "SELECT 1" &> /dev/null; then
        print_success "로컬 DB 연결 성공 (localhost:$LOCAL_PORT)"
    else
        print_error "로컬 DB 연결 실패 (localhost:$LOCAL_PORT)"
        print_info "Docker Compose가 실행 중인지 확인하세요: docker compose ps"
        exit 1
    fi
}
