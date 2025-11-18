# Top-level Dockerfile (multi-stage, for both frontend/backend via targets)

# === Base Python Image for Backend ===
FROM python:3.11-slim AS backend-base
WORKDIR /app
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
COPY backend/requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# === Node Image for Frontend ===
FROM node:20.9.0-alpine AS frontend-build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend ./
RUN npm run build

# === Backend Final ===
FROM backend-base AS backend-final
WORKDIR /app
COPY backend .
COPY --from=frontend-build /app/.next ./frontend/.next
COPY --from=frontend-build /app/public ./frontend/public
EXPOSE 8000
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# === Frontend Dev (optional target) ===
FROM node:20.9.0-alpine AS frontend-dev
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend ./
EXPOSE 3000
CMD ["npm", "run", "dev"]
