FROM node:20-alpine AS frontend-build

WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/src ./src
RUN npm run build

FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=5000

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY ml ./ml
COPY --from=frontend-build /ui/dist ./frontend/dist
COPY backend/model_artifacts ./backend/model_artifacts
COPY README.md ./README.md

EXPOSE 5000
CMD ["python", "-m", "backend.app.main"]
