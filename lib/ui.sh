#!/bin/bash

# ==================== UI 출력 함수 ====================

print_header() {
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}🗄️  MySQL Auto Dump v2.0.0${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

print_step() {
    echo ""
    echo -e "${BLUE}📋 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${CYAN}ℹ️  $1${NC}"
}

print_completion() {
    echo ""
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}✅ 덤프 완료!${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}스키마:     ${NC}$SCHEMA"
    echo -e "${CYAN}덤프 파일:  ${NC}$DUMP_FILE"
    echo -e "${CYAN}로컬 DB:    ${NC}localhost:$LOCAL_PORT/$SCHEMA"
    echo ""
    echo -e "${GREEN}이제 로컬에서 자유롭게 테스트하세요! 🎉${NC}"
    echo ""
}

usage() {
    echo "사용법: auto-dump -s <schema> -H <host> -u <user> -p <password> [옵션]"
    echo ""
    echo "필수 옵션:"
    echo "  -s, --schema     덤프할 스키마명"
    echo "  -H, --host       개발 서버 호스트"
    echo "  -u, --user       개발 서버 사용자명"
    echo "  -p, --password   개발 서버 비밀번호"
    echo ""
    echo "선택 옵션:"
    echo "  -P, --port       개발 서버 포트 (기본: 3306)"
    echo "  -h, --help       도움말 출력"
    echo ""
    echo "예시:"
    echo "  auto-dump -s mydb -H dev-server.com -u dev_user -p mypass"
    echo "  auto-dump -s mydb -H 192.168.1.100 -P 3307 -u admin -p secret"
}
