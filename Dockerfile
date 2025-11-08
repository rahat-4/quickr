# Pull base image
FROM python:3.11.5-slim-bullseye

# Set environment variables
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies for building wheels (including for netifaces)
RUN apt-get update && apt-get install -y \
    build-essential \
    libffi-dev \
    python3-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /quikcr

# Copy requirements file and Install dependencies
COPY ./requirements.txt .
RUN python -m pip install --upgrade setuptools pip

# Install Python dependencies and prefer pre-built wheels where available
RUN pip install --prefer-binary -r requirements.txt

# Install certbot and curl (uncomment if needed)
# RUN apt update && apt install certbot -y && apt-get install curl -y

# Copy project files
COPY . .