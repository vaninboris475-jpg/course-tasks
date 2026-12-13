FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend.py .

CMD ["gunicorn", "--bind", "unix:/run/kitty/backend.sock", "--umask", "0", "backend:app"]
