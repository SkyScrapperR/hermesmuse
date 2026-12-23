# Netflix Cookie System - Docker Deployment
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ ./backend/
COPY attacks/ ./attacks/
COPY frontend/ ./frontend/
COPY database/ ./database/
COPY cli.py .

# Create non-root user
RUN useradd -m -s /bin/bash cookiebot && \
    chown -R cookiebot:cookiebot /app
USER cookiebot

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/stats')" || exit 1

# Run
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
