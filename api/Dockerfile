FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY otf_api_server.py .

EXPOSE 8484

CMD ["uvicorn", "otf_api_server:app", "--host", "0.0.0.0", "--port", "8484"]
