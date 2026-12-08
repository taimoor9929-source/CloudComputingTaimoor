FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=5000

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY ml ./ml
COPY frontend/dist ./frontend/dist
COPY backend/model_artifacts ./backend/model_artifacts
COPY README.md ./README.md

EXPOSE 5000
CMD ["python", "-m", "backend.app.main"]
