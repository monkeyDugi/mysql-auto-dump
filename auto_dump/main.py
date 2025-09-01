"""MySQL Auto Dump 메인 진입점"""

import argparse
import sys
import os
from typing import Optional

from rich.console import Console
from rich.panel import Panel

from .config import get_local_db_config
from .exceptions import AutoDumpError, ConfigError
from .database import DatabaseManager
from .dumper import MySQLDumper
from .ui import ProgressUI


console = Console()


def parse_arguments() -> argparse.Namespace:
    """
    명령줄 인자 파싱
    
    Returns:
        파싱된 인자들
    """
    parser = argparse.ArgumentParser(
        description='MySQL 데이터베이스를 로컬로 자동 덤프',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
예시:
  auto-dump -s user_service -H dev-server.com -u dev_user -p mypass
  auto-dump -s product_db -H 192.168.1.100 -P 3307 -u admin -p secret
        '''
    )
    
    parser.add_argument(
        '-s', '--schema',
        required=True,
        help='덤프할 스키마명 (필수)'
    )
    
    parser.add_argument(
        '-H', '--host',
        required=True,
        help='개발 서버 호스트 (예: dev-server.com)'
    )
    
    parser.add_argument(
        '-P', '--port',
        type=int,
        default=3306,
        help='개발 서버 포트 (기본: 3306)'
    )
    
    parser.add_argument(
        '-u', '--user',
        required=True,
        help='개발 서버 사용자명'
    )
    
    parser.add_argument(
        '-p', '--password',
        required=True,
        help='개발 서버 비밀번호'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='상세 로그 출력'
    )
    
    return parser.parse_args()


def print_welcome() -> None:
    """환영 메시지 출력"""
    welcome_text = """
🗄️  MySQL Auto Dump v1.0.0

자동으로 원본 DB에서 데이터를 덤프하여 로컬 DB에 복원합니다.
    """
    console.print(Panel(welcome_text.strip(), style="blue", padding=(1, 2)))


def validate_environment() -> None:
    """
    실행 환경 검증
    
    Raises:
        AutoDumpError: 환경 검증 실패시
    """
    # dumps 디렉토리 확인/생성
    dumps_dir = 'dumps'
    if not os.path.exists(dumps_dir):
        try:
            os.makedirs(dumps_dir)
            console.print(f"✅ {dumps_dir}/ 디렉토리 생성")
        except Exception as e:
            raise AutoDumpError(f"dumps 디렉토리 생성 실패: {e}")
    
    # mysqldump 명령어 확인
    import shutil
    if not shutil.which('mysqldump'):
        raise AutoDumpError(
            "mysqldump 명령어를 찾을 수 없습니다.\n"
            "MySQL Workbench를 설치하세요: brew install --cask mysqlworkbench"
        )
    
    if not shutil.which('mysql'):
        raise AutoDumpError(
            "mysql 명령어를 찾을 수 없습니다.\n"
            "MySQL Workbench를 설치하세요: brew install --cask mysqlworkbench"
        )


def main() -> None:
    """메인 실행 함수"""
    try:
        # 인자 파싱
        args = parse_arguments()
        
        # 환영 메시지
        print_welcome()
        
        # 환경 검증
        console.print("🔍 실행 환경 검증 중...")
        validate_environment()
        
        # 개발 서버 설정 구성
        console.print("📄 개발 서버 연결 정보 설정")
        source_config = {
            'host': args.host,
            'port': args.port,
            'user': args.user,
            'password': args.password
        }
        local_config = get_local_db_config()
        
        # UI 초기화
        ui = ProgressUI(verbose=args.verbose)
        
        # 데이터베이스 매니저 초기화
        db_manager = DatabaseManager(
            source_config=source_config,
            local_config=local_config,
            ui=ui
        )
        
        # 덤퍼 초기화
        dumper = MySQLDumper(
            source_config=source_config,
            local_config=local_config,
            schema_name=args.schema,
            ui=ui
        )
        
        # 실행
        console.print(f"🚀 '{args.schema}' 스키마 덤프 시작")
        
        # 1. DB 연결 테스트
        ui.show_step("데이터베이스 연결 확인")
        db_manager.test_connections()
        
        # 2. 로컬 스키마 준비
        ui.show_step("로컬 스키마 준비")
        db_manager.prepare_local_schema(args.schema)
        
        # 3. 덤프 실행
        ui.show_step("데이터 덤프")
        dump_file = dumper.dump_schema()
        
        # 4. 데이터 복원
        ui.show_step("데이터 복원")
        dumper.restore_schema(dump_file)
        
        # 완료 메시지
        console.print()
        success_message = f"""
✅ 덤프 완료!

스키마: {args.schema}
덤프 파일: {dump_file}
로컬 DB: localhost:3312/{args.schema}

이제 로컬에서 자유롭게 테스트하세요! 🎉
        """
        console.print(Panel(success_message.strip(), style="green", padding=(1, 2)))
        
    except ConfigError as e:
        console.print(f"❌ 설정 에러: {e}", style="red")
        sys.exit(1)
        
    except AutoDumpError as e:
        console.print(f"❌ 에러: {e}", style="red")
        sys.exit(1)
        
    except KeyboardInterrupt:
        console.print("\n⚠️  사용자에 의해 중단됨", style="yellow")
        sys.exit(1)
        
    except Exception as e:
        console.print(f"❌ 예상치 못한 에러: {e}", style="red")
        if args.verbose if 'args' in locals() else False:
            import traceback
            console.print(traceback.format_exc())
        sys.exit(1)


if __name__ == '__main__':
    main()