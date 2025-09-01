"""커스텀 예외 클래스들"""


class AutoDumpError(Exception):
    """기본 auto-dump 에러"""
    pass


class ConfigError(AutoDumpError):
    """설정 파일 관련 에러"""
    pass


class DatabaseError(AutoDumpError):
    """데이터베이스 연결/작업 관련 에러"""
    pass


class DumpError(AutoDumpError):
    """덤프 실행 관련 에러"""
    pass


class RestoreError(AutoDumpError):
    """복원 실행 관련 에러"""
    pass