FROM python:3.14-slim
WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY server.py tools.py schedule.json ./
USER 10001
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "8000"]
