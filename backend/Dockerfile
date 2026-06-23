FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System dependencies: Tesseract OCR engine + Russian/English language packs.
# Used by RealImageContentExtractor when USE_REAL_OCR=true (mock fallback otherwise).
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        tesseract-ocr-eng \
        tesseract-ocr-rus \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for better layer caching.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Sanity check that pytesseract can locate the tesseract binary.
RUN python -c "import pytesseract; print('tesseract:', pytesseract.get_tesseract_version())"

# Application code.
COPY . .

# Local upload storage (mounted as a volume in docker-compose).
RUN mkdir -p /app/storage/uploads

RUN chmod +x entrypoint.sh

EXPOSE 8000

# Invoked via `sh` so it runs even when the working tree is bind-mounted
# (host file permissions then apply) in docker-compose.
CMD ["sh", "entrypoint.sh"]
