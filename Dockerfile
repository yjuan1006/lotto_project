FROM python:3.12-slim

# 작업 디렉터리 설정
WORKDIR /app

# 필요한 패키지 사전 복사 + 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 소스 전체 복사
COPY . .

# Django 서버 실행 (개발용)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]