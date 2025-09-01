"""MySQL Auto Dump 패키지 설정"""

from setuptools import setup, find_packages
import os

# README 파일 읽기
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'USAGE.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ''

setup(
    name='mysql-auto-dump',
    version='1.0.0',
    description='MySQL 데이터베이스를 로컬로 자동 덤프하는 도구',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='Developer',
    author_email='developer@example.com',
    url='https://github.com/developer/mysql-auto-dump',
    
    # 패키지 설정
    packages=find_packages(),
    python_requires='>=3.8',
    
    # 의존성 설정
    install_requires=[
        'PyMySQL>=1.0.0',
        'rich>=13.0.0',
        'PyYAML>=6.0',
    ],
    
    # 명령어 등록 - 여기가 핵심!
    entry_points={
        'console_scripts': [
            'auto-dump=auto_dump.main:main',  # auto-dump 명령어 → auto_dump.main.main() 함수 실행
        ],
    },
    
    # 분류
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Database',
        'Topic :: System :: Archiving :: Backup',
    ],
    
    # 추가 파일 포함
    include_package_data=True,
    zip_safe=False,
)