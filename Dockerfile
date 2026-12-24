FROM python:3.11-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run automated unit tests during container build to guarantee image integrity
RUN python -m tests.test_agents

CMD ["python", "quickstart.py"]
