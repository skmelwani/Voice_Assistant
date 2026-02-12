# Lightweight Python base image
FROM python:3.10-slim

# Install ffmpeg (needed for mp4 → wav conversion)
RUN apt-get update && apt-get install -y ffmpeg \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory inside container
WORKDIR /app

# Copy requirements first (best practice)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files into container
COPY . .

# Default command
CMD ["python", "main_hybrid.py"]
