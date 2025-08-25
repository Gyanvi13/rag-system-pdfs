FROM python:3.11-slim


# OS deps for OCR & pdf raster
RUN apt-get update && apt-get install -y \
tesseract-ocr \
libtesseract-dev \
poppler-utils \
build-essential \
&& rm -rf /var/lib/apt/lists/*


WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt


COPY . /app
ENV PYTHONPATH=/app


EXPOSE 8000