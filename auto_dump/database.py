"""데이터베이스 연결 및 관리"""

import pymysql
import pymysql.cursors
from typing import Dict, Any, Optional
from contextlib import contextmanager

from .exceptions import DatabaseError
from .ui import ProgressUI
from .config import get_local_db_root_config


class DatabaseManager:
    """데이터베이스 연결 및 관리 클래스"""
    
    def __init__(self, source_config: Dict[str, Any], local_config: Dict[str, Any], ui: ProgressUI):
        """
        초기화
        
        Args:
            source_config: 원본 DB 설정
            local_config: 로컬 DB 설정  
            ui: UI 객체
        """
        self.source_config = source_config
        self.local_config = local_config
        self.ui = ui
        
    @contextmanager
    def get_source_connection(self):
        """
        원본 DB 연결 컨텍스트 매니저
        
        Yields:
            pymysql.Connection: 원본 DB 연결 객체
        """
        connection = None
        try:
            connection = pymysql.connect(
                host=str(self.source_config['host']),
                port=int(self.source_config['port']),
                user=str(self.source_config['user']),
                password=str(self.source_config['password']),
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=10
            )
            yield connection
            
        except pymysql.Error as e:
            raise DatabaseError(f"원본 DB 연결 실패: {e}")
        except Exception as e:
            raise DatabaseError(f"원본 DB 연결 중 에러: {e}")
        finally:
            if connection:
                connection.close()
    
    @contextmanager  
    def get_local_connection(self, database: Optional[str] = None):
        """
        로컬 DB 연결 컨텍스트 매니저 (wooriga_dev 사용자)
        
        Args:
            database: 연결할 데이터베이스명 (None이면 DB 지정 안함)
            
        Yields:
            pymysql.Connection: 로컬 DB 연결 객체
        """
        connection = None
        try:
            connection_params = {
                'host': str(self.local_config['host']),
                'port': int(self.local_config['port']),
                'user': str(self.local_config['user']),
                'password': str(self.local_config['password']),
                'charset': 'utf8mb4',
                'cursorclass': pymysql.cursors.DictCursor,
                'connect_timeout': 10
            }
            
            # 데이터베이스 지정이 있으면 추가
            if database:
                connection_params['database'] = database
                
            connection = pymysql.connect(**connection_params)
            yield connection
            
        except pymysql.Error as e:
            raise DatabaseError(f"로컬 DB 연결 실패: {e}")
        except Exception as e:
            raise DatabaseError(f"로컬 DB 연결 중 에러: {e}")
        finally:
            if connection:
                connection.close()

    @contextmanager  
    def get_local_root_connection(self, database: Optional[str] = None):
        """
        로컬 DB root 연결 컨텍스트 매니저 (스키마 생성/삭제/권한 부여용)
        
        Args:
            database: 연결할 데이터베이스명 (None이면 DB 지정 안함)
            
        Yields:
            pymysql.Connection: 로컬 DB 연결 객체
        """
        connection = None
        try:
            root_config = get_local_db_root_config()
            connection_params = {
                'host': str(root_config['host']),
                'port': int(root_config['port']),
                'user': str(root_config['user']),
                'password': str(root_config['password']),
                'charset': 'utf8mb4',
                'cursorclass': pymysql.cursors.DictCursor,
                'connect_timeout': 10
            }
            
            # 데이터베이스 지정이 있으면 추가
            if database:
                connection_params['database'] = database
                
            connection = pymysql.connect(**connection_params)
            yield connection
            
        except pymysql.Error as e:
            raise DatabaseError(f"로컬 DB root 연결 실패: {e}")
        except Exception as e:
            raise DatabaseError(f"로컬 DB root 연결 중 에러: {e}")
        finally:
            if connection:
                connection.close()
    
    def test_connections(self) -> None:
        """
        양쪽 DB 연결 테스트
        
        Raises:
            DatabaseError: 연결 실패시
        """
        # 원본 DB 연결 테스트
        try:
            with self.get_source_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT VERSION() as version")
                    result = cursor.fetchone()
                    version = result['version'] if result else 'Unknown'
                    self.ui.print_success(f"원본 DB 연결 성공 ({self.source_config['host']}) - MySQL {version}")
                    
        except Exception as e:
            raise DatabaseError(f"원본 DB 연결 테스트 실패: {e}")
        
        # 로컬 DB 연결 테스트  
        try:
            with self.get_local_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT VERSION() as version")
                    result = cursor.fetchone()
                    version = result['version'] if result else 'Unknown'
                    self.ui.print_success(f"로컬 DB 연결 성공 (localhost:3312) - MySQL {version}")
                    
        except Exception as e:
            raise DatabaseError(f"로컬 DB 연결 테스트 실패: {e}")
    
    def schema_exists(self, schema_name: str, is_local: bool = True) -> bool:
        """
        스키마 존재 여부 확인
        
        Args:
            schema_name: 스키마명
            is_local: True면 로컬 DB, False면 원본 DB
            
        Returns:
            스키마 존재 여부
        """
        try:
            connection_method = self.get_local_connection if is_local else self.get_source_connection
            
            with connection_method() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s",
                        (schema_name,)
                    )
                    return cursor.fetchone() is not None
                    
        except Exception as e:
            self.ui.print_error(f"스키마 존재 여부 확인 실패: {e}")
            return False
    
    def prepare_local_schema(self, schema_name: str) -> None:
        """
        로컬 DB에 스키마 준비 (기존 삭제 후 새로 생성, wooriga_dev에게 권한 부여)
        
        Args:
            schema_name: 스키마명
            
        Raises:
            DatabaseError: 스키마 준비 실패시
        """
        try:
            # root 권한으로 스키마 생성/삭제/권한 부여
            with self.get_local_root_connection() as conn:
                with conn.cursor() as cursor:
                    # 기존 스키마 삭제
                    if self.schema_exists(schema_name, is_local=True):
                        self.ui.print_info(f"기존 스키마 '{schema_name}' 삭제 중...")
                        cursor.execute(f"DROP DATABASE `{schema_name}`")
                        self.ui.print_success("기존 스키마 삭제 완료")
                    
                    # 새 스키마 생성  
                    self.ui.print_info(f"새 스키마 '{schema_name}' 생성 중...")
                    cursor.execute(f"CREATE DATABASE `{schema_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                    self.ui.print_success("새 스키마 생성 완료")
                    
                    # wooriga_dev에게 스키마 권한 부여
                    self.ui.print_info(f"wooriga_dev 사용자에게 '{schema_name}' 스키마 권한 부여 중...")
                    cursor.execute(f"GRANT ALL PRIVILEGES ON `{schema_name}`.* TO 'wooriga_dev'@'%'")
                    cursor.execute("FLUSH PRIVILEGES")
                    self.ui.print_success("권한 부여 완료")
                    
                    # 변경사항 커밋
                    conn.commit()
                    
        except pymysql.Error as e:
            raise DatabaseError(f"로컬 스키마 준비 실패: {e}")
        except Exception as e:
            raise DatabaseError(f"스키마 준비 중 에러: {e}")
    
    def get_table_count(self, schema_name: str, is_local: bool = False) -> int:
        """
        스키마의 테이블 개수 조회
        
        Args:
            schema_name: 스키마명
            is_local: True면 로컬 DB, False면 원본 DB
            
        Returns:
            테이블 개수
        """
        try:
            connection_method = self.get_local_connection if is_local else self.get_source_connection
            
            with connection_method() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT COUNT(*) as table_count 
                        FROM information_schema.tables 
                        WHERE table_schema = %s AND table_type = 'BASE TABLE'
                    """, (schema_name,))
                    
                    result = cursor.fetchone()
                    return result['table_count'] if result else 0
                    
        except Exception as e:
            self.ui.print_warning(f"테이블 개수 조회 실패: {e}")
            return 0