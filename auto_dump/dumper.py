"""MySQL 덤프 및 복원 기능"""

import os
import subprocess
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional

from .exceptions import DumpError, RestoreError
from .ui import ProgressUI


class MySQLDumper:
    """MySQL 덤프 및 복원 클래스"""
    
    def __init__(self, source_config: Dict[str, Any], local_config: Dict[str, Any], 
                 schema_name: str, ui: ProgressUI):
        """
        초기화
        
        Args:
            source_config: 원본 DB 설정
            local_config: 로컬 DB 설정
            schema_name: 덤프할 스키마명
            ui: UI 객체
        """
        self.source_config = source_config
        self.local_config = local_config
        self.schema_name = schema_name
        self.ui = ui
        
        # dumps 디렉토리 확인
        self.dumps_dir = 'dumps'
        if not os.path.exists(self.dumps_dir):
            os.makedirs(self.dumps_dir)
    
    def _generate_dump_filename(self) -> str:
        """
        덤프 파일명 생성
        
        Returns:
            덤프 파일 전체 경로
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.schema_name}_{timestamp}.sql"
        return os.path.join(self.dumps_dir, filename)
    
    def _build_mysqldump_command(self, dump_file: str) -> List[str]:
        """
        mysqldump 명령어 생성
        
        Args:
            dump_file: 덤프 파일 경로
            
        Returns:
            명령어 리스트
        """
        # Docker 컨테이너 내부에서 mysqldump 실행 (버전 호환성 해결)
        cmd = [
            'docker', 'compose', 'exec', '-T', 'mysql-service',
            'mysqldump',
            f'--host={self.source_config["host"]}',
            f'--port=3306',  # 컨테이너 내부에서는 3306 포트 사용
            f'--user={self.source_config["user"]}',
            f'--password={self.source_config["password"]}',
            '--protocol=TCP',          # TCP 연결 강제
            
            # 성능 및 일관성 옵션
            '--single-transaction',    # InnoDB 일관성 보장
            '--routines',             # 저장 프로시저, 함수 포함
            '--triggers',             # 트리거 포함
            '--events',               # 이벤트 포함
            '--quick',                # 메모리 사용량 최소화
            '--lock-tables=false',    # 테이블 락 방지
            '--set-gtid-purged=OFF',  # GTID 관련 문제 방지
            '--column-statistics=0',  # MySQL 8.0 호환성 (LIBRARIES 테이블 문제 방지)
            
            # 문자셋 설정
            '--default-character-set=utf8mb4',
            '--hex-blob',             # 바이너리 데이터 안전 처리
            
            # 스키마명
            self.schema_name
        ]
        
        return cmd
    
    def _build_mysql_command(self, dump_file: str) -> List[str]:
        """
        mysql 복원 명령어 생성
        
        Args:
            dump_file: 덤프 파일 경로
            
        Returns:
            명령어 리스트
        """
        cmd = [
            'mysql',
            f'--host={self.local_config["host"]}',
            f'--port={self.local_config["port"]}',
            f'--user={self.local_config["user"]}',
            f'--password={self.local_config["password"]}',
            '--protocol=TCP',          # TCP 연결 강제 (Unix socket 방지)
            
            # 문자셋 설정
            '--default-character-set=utf8mb4',
            
            # 대상 스키마
            self.schema_name
        ]
        
        return cmd
    
    def dump_schema(self) -> str:
        """
        스키마 덤프 실행
        
        Returns:
            생성된 덤프 파일 경로
            
        Raises:
            DumpError: 덤프 실패시
        """
        dump_file = self._generate_dump_filename()
        
        try:
            # 명령어 생성
            cmd = self._build_mysqldump_command(dump_file)
            
            self.ui.print_info(f"덤프 파일: {dump_file}")
            self.ui.print_verbose(f"명령어: {' '.join(cmd[:3])} [보안상 생략]")
            
            # 진행률 표시와 함께 덤프 실행
            with self.ui.show_file_progress(dump_file, "MySQL 덤프 진행") as progress:
                
                with open(dump_file, 'w', encoding='utf-8') as f:
                    process = subprocess.Popen(
                        cmd,
                        stdout=f,
                        stderr=subprocess.PIPE,
                        encoding='utf-8'
                    )
                    
                    # 프로세스 완료 대기
                    stdout, stderr = process.communicate()
                    
                    if process.returncode != 0:
                        # 에러 발생시에도 디버깅을 위해 파일 보존
                        self.ui.print_warning(f"덤프 실패했지만 디버깅용으로 파일 보존: {dump_file}")
                        raise DumpError(f"mysqldump 실행 실패 (코드: {process.returncode}): {stderr}")
                    
                    # stderr에 warning이 있어도 성공으로 처리 (MySQL warning은 에러가 아님)
                    if stderr and self.ui.verbose:
                        self.ui.print_verbose(f"mysqldump 경고: {stderr}")
            
            # 파일 크기 확인
            if not os.path.exists(dump_file):
                raise DumpError("덤프 파일이 생성되지 않았습니다")
                
            file_size = os.path.getsize(dump_file)
            if file_size == 0:
                raise DumpError("덤프 파일이 비어있습니다. 스키마가 존재하는지 확인하세요.")
                
            size_mb = file_size / 1024 / 1024
            self.ui.print_success(f"덤프 완료: {dump_file} ({size_mb:.1f} MB)")
            
            return dump_file
            
        except subprocess.TimeoutExpired:
            if os.path.exists(dump_file):
                os.remove(dump_file)
            raise DumpError("덤프 시간 초과")
            
        except Exception as e:
            # 에러 발생시에도 디버깅을 위해 파일 보존
            if os.path.exists(dump_file):
                self.ui.print_warning(f"에러 발생했지만 디버깅용으로 파일 보존: {dump_file}")
            raise DumpError(f"덤프 실행 중 에러: {e}")
    
    def restore_schema(self, dump_file: str) -> None:
        """
        스키마 복원 실행
        
        Args:
            dump_file: 복원할 덤프 파일 경로
            
        Raises:
            RestoreError: 복원 실패시
        """
        if not os.path.exists(dump_file):
            raise RestoreError(f"덤프 파일을 찾을 수 없습니다: {dump_file}")
            
        try:
            # 명령어 생성
            cmd = self._build_mysql_command(dump_file)
            
            self.ui.print_info(f"복원 대상: {dump_file}")
            self.ui.print_verbose(f"명령어: {' '.join(cmd[:3])} [보안상 생략]")
            
            # 파일 크기 기준 진행률 표시
            file_size = os.path.getsize(dump_file)
            size_mb = file_size / 1024 / 1024
            
            self.ui.print_info(f"복원 시작 ({size_mb:.1f} MB)")
            
            # 복원 실행
            def restore_task():
                with open(dump_file, 'r', encoding='utf-8') as f:
                    process = subprocess.Popen(
                        cmd,
                        stdin=f,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        encoding='utf-8'
                    )
                    
                    stdout, stderr = process.communicate()
                    
                    if process.returncode != 0:
                        raise RestoreError(f"mysql 복원 실패 (코드: {process.returncode}): {stderr}")
                    
                    # stderr에 warning이 있어도 성공으로 처리 (MySQL warning은 에러가 아님)
                    return stdout, stderr
            
            # 스피너와 함께 복원 실행
            stdout, stderr = self.ui.show_progress_spinner("데이터 복원 중...", restore_task)
            
            self.ui.print_success(f"복원 완료: localhost:3312/{self.schema_name}")
            
            # 복원 결과 로그 출력 (verbose 모드)
            if stdout and self.ui.verbose:
                self.ui.print_verbose(f"복원 출력: {stdout}")
            if stderr and self.ui.verbose:
                self.ui.print_verbose(f"복원 경고: {stderr}")
            
        except Exception as e:
            raise RestoreError(f"복원 실행 중 에러: {e}")
    
    def validate_dump_file(self, dump_file: str) -> bool:
        """
        덤프 파일 유효성 검증
        
        Args:
            dump_file: 검증할 덤프 파일 경로
            
        Returns:
            유효성 여부
        """
        try:
            if not os.path.exists(dump_file):
                self.ui.print_error(f"덤프 파일이 존재하지 않습니다: {dump_file}")
                return False
                
            file_size = os.path.getsize(dump_file)
            if file_size == 0:
                self.ui.print_error("덤프 파일이 비어있습니다")
                return False
                
            # 파일 헤더 확인 (MySQL 덤프 파일인지)
            with open(dump_file, 'r', encoding='utf-8') as f:
                first_lines = f.read(1000)
                if 'MySQL dump' not in first_lines:
                    self.ui.print_warning("MySQL 덤프 파일 형식이 아닐 수 있습니다")
                    
            return True
            
        except Exception as e:
            self.ui.print_error(f"덤프 파일 검증 중 에러: {e}")
            return False
    
    def get_existing_dumps(self) -> List[str]:
        """
        현재 스키마의 기존 덤프 파일 목록 조회
        
        Returns:
            덤프 파일 경로 리스트 (최신순)
        """
        try:
            if not os.path.exists(self.dumps_dir):
                return []
                
            # 현재 스키마의 덤프 파일들만 필터링
            dump_files = []
            for filename in os.listdir(self.dumps_dir):
                if filename.startswith(f"{self.schema_name}_") and filename.endswith('.sql'):
                    filepath = os.path.join(self.dumps_dir, filename)
                    dump_files.append(filepath)
                    
            # 수정 시간 기준 최신순 정렬
            dump_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            
            return dump_files
            
        except Exception as e:
            self.ui.print_warning(f"기존 덤프 파일 조회 실패: {e}")
            return []