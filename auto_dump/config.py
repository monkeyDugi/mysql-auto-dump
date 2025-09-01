"""로컬 DB 설정 관리"""

from typing import Dict, Any


def get_local_db_config() -> Dict[str, Any]:
    """
    로컬 DB 설정 반환 (docker-compose.yml 기준)
    
    Returns:
        로컬 DB 설정 딕셔너리
    """
    return {
        'host': '127.0.0.1',  # localhost 대신 127.0.0.1 사용 (TCP 연결 강제)
        'port': 3312,
        'user': 'root',
        'password': '1234'
    }