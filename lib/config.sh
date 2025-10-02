#!/bin/bash

# ==================== 설정 및 초기화 ====================

# 기본값 설정
init_config() {
    # 개발 서버 설정
    DEV_PORT=3306

    # 로컬 DB 설정 (환경변수 또는 기본값)
    LOCAL_HOST="127.0.0.1"
    LOCAL_PORT="${LOCAL_DB_PORT:-3312}"
    LOCAL_USER="${LOCAL_DB_USER:-wooriga_dev}"
    LOCAL_PASSWORD="${LOCAL_DB_PASSWORD:-1234}"
    LOCAL_ROOT_USER="${LOCAL_DB_ROOT_USER:-root}"
    LOCAL_ROOT_PASSWORD="${LOCAL_DB_ROOT_PASSWORD:-1234}"
}

# 명령줄 인자 파싱
parse_arguments() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            -s|--schema)
                SCHEMA="$2"
                shift 2
                ;;
            -H|--host)
                DEV_HOST="$2"
                shift 2
                ;;
            -P|--port)
                DEV_PORT="$2"
                shift 2
                ;;
            -u|--user)
                DEV_USER="$2"
                shift 2
                ;;
            -p|--password)
                DEV_PASSWORD="$2"
                shift 2
                ;;
            -h|--help)
                usage
                exit 0
                ;;
            *)
                print_error "알 수 없는 옵션: $1"
                usage
                exit 1
                ;;
        esac
    done
}

# 필수 파라미터 검증
validate_required_params() {
    if [ -z "$SCHEMA" ] || [ -z "$DEV_HOST" ] || [ -z "$DEV_USER" ] || [ -z "$DEV_PASSWORD" ]; then
        print_error "필수 파라미터가 누락되었습니다"
        echo ""
        usage
        exit 1
    fi
}
