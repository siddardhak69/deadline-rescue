FROM python:3.11-slim
WORKDIR /srv
RUN pip install --no-cache-dir fastapi uvicorn python-multipart "psycopg[binary]>=3.2,<4" && mkdir /data && chown 10001 /data
COPY app/submit.py app/submit.py
COPY portal/server.py portal/index.html portal/
USER 10001
CMD ["python", "-m", "uvicorn", "portal.server:app", "--host", "0.0.0.0", "--port", "8000"]
