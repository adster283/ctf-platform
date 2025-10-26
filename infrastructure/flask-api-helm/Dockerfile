FROM python:3.12-slim

# Install helm
RUN apt-get update && apt-get install -y curl bash \
    && curl -fsSL https://get.helm.sh/helm-v3.14.0-linux-amd64.tar.gz \
    | tar -xz && mv linux-amd64/helm /usr/local/bin/helm && rm -rf linux-amd64 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Copy charts to /charts for Helm
COPY challenge-charts /charts

# Run Flask
CMD ["python", "app.py"]
