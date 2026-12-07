# GIVEN FILE, don't edit (sha256 checked by the review). Today's work is the Kubernetes side.
# Build (from skills/k8s-rollout/app):
#   docker build -t quotes:1.0.0 --build-arg APP_VERSION=1.0.0 .
#   docker build -t quotes:1.2.0 --build-arg APP_VERSION=1.2.0 --build-arg FAIL_READINESS=true .   # the bad release
FROM python:3.12-slim

ARG APP_VERSION=0.0.0-dev
ARG FAIL_READINESS=false
ENV APP_VERSION=${APP_VERSION} \
    FAIL_READINESS=${FAIL_READINESS} \
    PORT=8080 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY app.py .
USER 10001:10001
EXPOSE 8080
CMD ["python3", "/app/app.py"]
