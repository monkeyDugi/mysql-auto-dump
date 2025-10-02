#!/bin/bash

# ==================== UI 출력 함수 ====================

print_header() {
    local username=$(whoami)
    echo ""
    echo -e "── ${YELLOW}Monkey Dump${NC} v2.0.0 ─────────────────────────────────────────────"
    echo -e "│                           │ ${CYAN}개발 서버의 MySQL을 로컬로 자동 덤프${NC}"
    echo -e "│  ${GREEN}Welcome back ${YELLOW}${username}${GREEN}!${NC}  │ 원숭이처럼 빠르게 데이터를 옮겨드립니다"
    echo -e "│                           │"
    echo -e "│       ${YELLOW}▗▄▄▄▄▄▖${NC}            │ ${BLUE}주요 기능:${NC}"
    echo -e "│      ${YELLOW}▗▟${NC}${RED}●${NC}  ${RED}●${YELLOW}▙▖${NC}           │ ${GREEN}✓${NC} 개발 DB → 로컬 DB 자동 덤프"
    echo -e "│      ${YELLOW}▐${NC} ${YELLOW}▝▀▀▀▘${NC} ${YELLOW}▌${NC}           │ ${GREEN}✓${NC} 기존 스키마 자동 삭제 및 재생성"
    echo -e "│       ${YELLOW}▝▜▄▄▄▟▘${NC}            │ ${GREEN}✓${NC} 색상 있는 진행 상황 표시"
    echo -e "│                           │ ${GREEN}✓${NC} 빠르고 간단한 실행"
    echo -e "│ ${CYAN}Shell Script${NC} · ${GREEN}No Docker${NC} │"
    echo -e "└───────────────────────────┴───────────────────────────────────────────"
    echo ""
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
    local username=$(whoami)
    echo ""
    echo -e "── ${YELLOW}Monkey Dump${NC} v2.0.0 ─────────────────────────────────────────────"
    echo -e "│                           │"
    echo -e "│       ${YELLOW}▗▄▄▄▄▄▖${NC}             │ ${BLUE}주요 기능:${NC}"
    echo -e "│      ${YELLOW}▗▟${NC}${RED}●${NC}  ${RED}●${YELLOW}▙▖${NC}             │ ${GREEN}✓${NC} 개발 DB → 로컬 DB 자동 덤프"
    echo -e "│      ${YELLOW}▐${NC} ${YELLOW}▝▀▀▀▘${NC} ${YELLOW}▌${NC}            │ ${GREEN}✓${NC} 기존 스키마 자동 삭제 및 재생성"
    echo -e "│       ${YELLOW}▝▜▄▄▄▟▘${NC}             │"
    echo -e "└───────────────────────────┴───────────────────────────────────────────"
    echo ""
    echo -e "${RED}⚠️  사전 준비사항 (필수!)${NC}"
    echo ""
    echo -e "${YELLOW}1️⃣  MySQL Workbench 설치${NC} ${BLUE}(mysqldump 명령어 포함)${NC}"
    echo -e "   ${GREEN}brew install --cask mysqlworkbench${NC}"
    echo ""
    echo -e "${YELLOW}2️⃣  로컬 MySQL 실행${NC} ${BLUE}(Docker Compose)${NC}"
    echo -e "   ${GREEN}docker compose up -d${NC}"
    echo -e "   ${BLUE}# 실행 확인:${NC} docker compose ps"
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${YELLOW}📖 사용법${NC}"
    echo -e "  auto-dump -s ${GREEN}<schema>${NC} -H ${GREEN}<host>${NC} -u ${GREEN}<user>${NC} -p ${GREEN}<password>${NC} [옵션]"
    echo ""
    echo -e "${YELLOW}📌 필수 옵션${NC}"
    echo -e "  ${CYAN}-s, --schema${NC}     덤프할 스키마명"
    echo -e "  ${CYAN}-H, --host${NC}       개발 서버 호스트"
    echo -e "  ${CYAN}-u, --user${NC}       개발 서버 사용자명"
    echo -e "  ${CYAN}-p, --password${NC}   개발 서버 비밀번호"
    echo ""
    echo -e "${YELLOW}⚙️  선택 옵션${NC}"
    echo -e "  ${CYAN}-P, --port${NC}       개발 서버 포트 ${BLUE}(기본: 3306)${NC}"
    echo -e "  ${CYAN}-h, --help${NC}       도움말 출력"
    echo ""
    echo -e "${YELLOW}💡 예시${NC}"
    echo -e "  ${GREEN}auto-dump${NC} -s mydb -H dev-server.com -u dev_user -p mypass"
    echo -e "  ${GREEN}auto-dump${NC} -s mydb -H 192.168.1.100 -P 3307 -u admin -p secret"
    echo ""
    echo -e "${BLUE}📚 더 자세한 내용은 README.md를 참고하세요${NC}"
    echo ""
}
