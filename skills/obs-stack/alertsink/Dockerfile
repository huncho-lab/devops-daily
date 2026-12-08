# GIVEN FILE, DON'T EDIT (criterion 14 checks its sha256).
FROM python:3.12.8-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /sink
COPY sink.py ./
USER 10001:10001
EXPOSE 9095
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=5 CMD ["python3", "sink.py", "-healthcheck"]
CMD ["python3", "sink.py"]
