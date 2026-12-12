FROM python:3.12-alpine
ENV PYTHONUNBUFFERED=1 NODE_NAME=node WEBHOOK_URL= PORT=8080 PING_SECONDS=300
WORKDIR /app
COPY server.py /app/server.py
EXPOSE 8080
CMD ["python", "/app/server.py"]
