# Production-Grade Container for Financial Document Pipeline
FROM python:3.11-slim

# Prevent python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies for PyMuPDF, OpenCV, Pillow and fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    tesseract-ocr \
    tesseract-ocr-vie \
    fonts-dejavu-core \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY financial_pipeline/requirements.txt requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . /app

# Ensure entrypoints are executable
RUN chmod +x run_pipeline.py scripts/run_pipeline.sh

ENTRYPOINT ["python3", "run_pipeline.py"]
CMD ["--year", "2025", "2026", "--quarters", "Q1", "Q2"]
