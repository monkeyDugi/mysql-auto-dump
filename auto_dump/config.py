"""로컬 DB 설정 관리"""

import os
from typing import Dict, Any


def get_local_db_config() -> Dict[str, Any]:
    """
    로컬 DB 설정 반환 (wooriga_dev 사용자용)
    
    Returns:
        로컬 DB 설정 딕셔너리
    """
    return {
        'host': '127.0.0.1',  # localhost 대신 127.0.0.1 사용 (TCP 연결 강제)
        'port': int(os.getenv('LOCAL_DB_PORT', '3312')),  # 환경변수에서 읽기, 기본값 3312
        'user': os.getenv('LOCAL_DB_USER', 'wooriga_dev'),  # 환경변수에서 읽기, 기본값 wooriga_dev
        'password': os.getenv('LOCAL_DB_PASSWORD', '1234')  # 환경변수에서 읽기, 기본값 1234
    }


def get_local_db_root_config() -> Dict[str, Any]:
    """
    로컬 DB 설정 반환 (root 사용자용 - 스키마 생성/삭제/권한 부여용)
    
    Returns:
        로컬 DB 설정 딕셔너리
    """
    return {
        'host': '127.0.0.1',  # localhost 대신 127.0.0.1 사용 (TCP 연결 강제)
        'port': int(os.getenv('LOCAL_DB_PORT', '3312')),  # 환경변수에서 읽기, 기본값 3312
        'user': os.getenv('LOCAL_DB_ROOT_USER', 'root'),  # 환경변수에서 읽기, 기본값 root
        'password': os.getenv('LOCAL_DB_ROOT_PASSWORD', '1234')  # 환경변수에서 읽기, 기본값 1234
    }