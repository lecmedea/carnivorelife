FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt
COPY backend /app/backend
COPY questionnaires/marathon.json /app/questionnaires/marathon.json
CMD ["sh", "-c", "gunicorn --chdir /app/backend --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 --timeout 45 app:application"]
