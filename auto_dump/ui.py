"""터미널 UI 및 진행률 표시"""

import time
import threading
from typing import Optional
from datetime import datetime

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.live import Live
from rich.panel import Panel
from rich.text import Text


class ProgressUI:
    """진행률 및 UI 표시 클래스"""
    
    def __init__(self, verbose: bool = False):
        """
        초기화
        
        Args:
            verbose: 상세 로그 출력 여부
        """
        self.console = Console()
        self.verbose = verbose
        self._current_step = ""
        self._start_time = None
        
    def show_step(self, step_name: str) -> None:
        """
        현재 단계 표시
        
        Args:
            step_name: 단계명
        """
        self._current_step = step_name
        self._start_time = datetime.now()
        
        self.console.print()
        step_text = Text(f"📋 {step_name}", style="bold cyan")
        self.console.print(Panel(step_text, padding=(0, 1), border_style="cyan"))
        
    def print_success(self, message: str) -> None:
        """성공 메시지 출력"""
        self.console.print(f"✅ {message}", style="green")
        
    def print_error(self, message: str) -> None:
        """에러 메시지 출력"""
        self.console.print(f"❌ {message}", style="red")
        
    def print_warning(self, message: str) -> None:
        """경고 메시지 출력"""
        self.console.print(f"⚠️  {message}", style="yellow")
        
    def print_info(self, message: str) -> None:
        """정보 메시지 출력"""
        self.console.print(f"ℹ️  {message}", style="blue")
        
    def print_verbose(self, message: str) -> None:
        """상세 로그 출력 (verbose 모드일 때만)"""
        if self.verbose:
            self.console.print(f"🔍 {message}", style="dim")
    
    def show_progress_spinner(self, message: str, task_func, *args, **kwargs):
        """
        스피너와 함께 작업 실행
        
        Args:
            message: 표시할 메시지
            task_func: 실행할 함수
            *args, **kwargs: 함수에 전달할 인자들
            
        Returns:
            함수 실행 결과
        """
        result = None
        exception = None
        
        def run_task():
            nonlocal result, exception
            try:
                result = task_func(*args, **kwargs)
            except Exception as e:
                exception = e
        
        # 작업을 별도 스레드에서 실행
        task_thread = threading.Thread(target=run_task)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
            transient=True
        ) as progress:
            task = progress.add_task(message, total=None)
            
            task_thread.start()
            
            # 스피너 표시하면서 작업 완료 대기
            while task_thread.is_alive():
                time.sleep(0.1)
            
            task_thread.join()
        
        # 예외 발생시 다시 throw
        if exception:
            raise exception
            
        return result
    
    def show_file_progress(self, file_path: str, description: str, check_interval: float = 1.0):
        """
        파일 생성 진행률 표시 (파일 크기 기준)
        
        Args:
            file_path: 모니터링할 파일 경로
            description: 진행률 설명
            check_interval: 체크 간격 (초)
            
        Returns:
            Progress 컨텍스트 매니저
        """
        return FileProgressMonitor(file_path, description, check_interval, self.console)
    
    def get_elapsed_time(self) -> str:
        """
        현재 단계 시작부터 경과 시간 반환
        
        Returns:
            경과 시간 문자열
        """
        if not self._start_time:
            return "0초"
            
        elapsed = datetime.now() - self._start_time
        total_seconds = int(elapsed.total_seconds())
        
        if total_seconds < 60:
            return f"{total_seconds}초"
        elif total_seconds < 3600:
            minutes = total_seconds // 60
            seconds = total_seconds % 60
            return f"{minutes}분 {seconds}초"
        else:
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            return f"{hours}시간 {minutes}분"


class FileProgressMonitor:
    """파일 진행률 모니터링 클래스"""
    
    def __init__(self, file_path: str, description: str, check_interval: float, console: Console):
        """
        초기화
        
        Args:
            file_path: 모니터링할 파일 경로
            description: 진행률 설명  
            check_interval: 체크 간격
            console: Rich 콘솔 객체
        """
        self.file_path = file_path
        self.description = description
        self.check_interval = check_interval
        self.console = console
        self._stop_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._progress: Optional[Progress] = None
        self._task_id = None
        
    def __enter__(self):
        """컨텍스트 매니저 진입"""
        import os
        
        self._progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TextColumn("({task.completed} KB)"),
            console=self.console,
            transient=False
        )
        
        self._progress.__enter__()
        self._task_id = self._progress.add_task(self.description, total=None)
        
        # 모니터링 스레드 시작
        self._monitor_thread = threading.Thread(target=self._monitor_file_size)
        self._monitor_thread.start()
        
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        # 모니터링 중지
        self._stop_monitoring = True
        
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            
        if self._progress:
            self._progress.__exit__(exc_type, exc_val, exc_tb)
    
    def _monitor_file_size(self):
        """파일 크기 모니터링"""
        import os
        
        while not self._stop_monitoring:
            try:
                if os.path.exists(self.file_path):
                    size_bytes = os.path.getsize(self.file_path)
                    size_kb = size_bytes // 1024
                    
                    if self._progress and self._task_id is not None:
                        self._progress.update(
                            self._task_id,
                            completed=size_kb,
                            description=f"{self.description} ({size_kb:,} KB)"
                        )
                        
                time.sleep(self.check_interval)
                
            except Exception:
                # 파일 접근 에러 등은 무시
                time.sleep(self.check_interval)