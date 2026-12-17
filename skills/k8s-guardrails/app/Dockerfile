# Given, don't edit. Build from skills/k8s-guardrails:  docker build -f app/Dockerfile -t probe:1.0.0 .
FROM python:3.12.8-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin app
COPY app/probe.py /app/probe.py
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["python3", "/app/probe.py"]
CMD ["serve"]
