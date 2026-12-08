# GIVEN FILE, DON'T EDIT (criterion 14 checks its sha256).
# Builds once app/instrumentation.py exists (you write it).
FROM python:3.12.8-slim
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY app.py instrumentation.py ./
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=5 CMD ["python3", "app.py", "-healthcheck"]
CMD ["python3", "app.py"]
