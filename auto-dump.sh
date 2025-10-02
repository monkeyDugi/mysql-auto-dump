#!/bin/bash

# ==================== MySQL Auto Dump ====================
# 개발 서버 DB를 로컬로 자동 덤프하는 스크립트
# Version: 2.0.0
# ========================================================

set -e  # 에러 발생시 즉시 종료

SCRIPT_DIR="."

# ==================== 라이브러리 로드 ====================
source "$SCRIPT_DIR/lib/colors.sh"
source "$SCRIPT_DIR/lib/ui.sh"
source "$SCRIPT_DIR/lib/config.sh"
source "$SCRIPT_DIR/lib/validation.sh"
source "$SCRIPT_DIR/lib/database.sh"

# ==================== 메인 실행 ====================
main() {
    # 설정 초기화
    init_config

    # 인자 파싱
    parse_arguments "$@"

    # 필수 파라미터 검증
    validate_required_params

    # 실행
    print_header
    check_requirements
    test_connections
    prepare_local_schema
    dump_schema
    restore_schema
    print_completion
}

# 스크립트 실행
main "$@"
