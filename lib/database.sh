#!/bin/bash

# ==================== 데이터베이스 작업 함수 ====================

prepare_local_schema() {
    print_step "로컬 스키마 준비"

    # root 권한으로 스키마 준비
    mysql \
        --host="$LOCAL_HOST" \
        --port="$LOCAL_PORT" \
        --user="$LOCAL_ROOT_USER" \
        --password="$LOCAL_ROOT_PASSWORD" \
        --protocol=TCP \
        -e "DROP DATABASE IF EXISTS \`$SCHEMA\`;
            CREATE DATABASE \`$SCHEMA\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
            GRANT ALL PRIVILEGES ON \`$SCHEMA\`.* TO '$LOCAL_USER'@'%';
            FLUSH PRIVILEGES;" 2>/dev/null

    print_success "스키마 '$SCHEMA' 준비 완료 (기존 삭제 → 새로 생성 → 권한 부여)"
}

dump_schema() {
    print_step "데이터 덤프"

    # 타임스탬프로 덤프 파일명 생성
    TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
    DUMP_FILE="dumps/${SCHEMA}_${TIMESTAMP}.sql"

    print_info "덤프 파일: $DUMP_FILE"

    # 로컬 mysqldump 직접 실행
    mysqldump \
        --host="$DEV_HOST" \
        --port="$DEV_PORT" \
        --user="$DEV_USER" \
        --password="$DEV_PASSWORD" \
        --protocol=TCP \
        --single-transaction \
        --routines \
        --triggers \
        --events \
        --quick \
        --lock-tables=false \
        --set-gtid-purged=OFF \
        --column-statistics=0 \
        --default-character-set=utf8mb4 \
        --hex-blob \
        "$SCHEMA" > "$DUMP_FILE" 2>/dev/null

    # 덤프 파일 검증
    if [ ! -f "$DUMP_FILE" ] || [ ! -s "$DUMP_FILE" ]; then
        print_error "덤프 파일 생성 실패"
        exit 1
    fi

    # 파일 크기 출력
    FILE_SIZE=$(du -h "$DUMP_FILE" | cut -f1)
    print_success "덤프 완료: $DUMP_FILE ($FILE_SIZE)"
}

restore_schema() {
    print_step "데이터 복원"

    print_info "복원 시작..."

    # 로컬 DB에 복원
    mysql \
        --host="$LOCAL_HOST" \
        --port="$LOCAL_PORT" \
        --user="$LOCAL_USER" \
        --password="$LOCAL_PASSWORD" \
        --protocol=TCP \
        --default-character-set=utf8mb4 \
        "$SCHEMA" < "$DUMP_FILE" 2>/dev/null

    print_success "복원 완료: localhost:$LOCAL_PORT/$SCHEMA"
}
