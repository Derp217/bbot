FROM python:3.11-slim

# Install FFmpeg dan dependensi sistem yang dibutuhkan untuk audio
RUN apt-get update && \
    apt-get install -y ffmpeg gcc python3-dev --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Tentukan folder kerja di dalam server
WORKDIR /app

# Copy file requirements terlebih dahulu (supaya build lebih cepat lewat cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh sisa file bot kamu ke dalam server
COPY . .

# Perintah untuk menjalankan bot
CMD ["python", "bot.py"]
