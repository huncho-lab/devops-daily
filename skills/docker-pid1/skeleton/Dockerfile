# MOVE TO: skills/docker-pid1/Dockerfile   (criterion 3). Build from skills/docker-pid1: docker build -t jobd:fixed .
# TODO FROM python:3.12.<patch>-slim (exact patch tag; a @sha256 digest on top is a bonus)
# TODO ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data
# TODO 3 OCI labels: org.opencontainers.image.source, .revision (from ARG GIT_SHA), .version (from ARG APP_VERSION)
# TODO a non-root user with uid/gid 10001 (no login shell needed); /data created and owned by 10001
#      (a named volume copies this ownership the first time it is mounted, see the unstick table)
# TODO COPY only app/jobd.py
# TODO USER 10001:10001, EXPOSE 8080
# TODO STOPSIGNAL SIGTERM (explicit, even though it is the default: say why in the README)
# TODO HEALTHCHECK in exec form using python3 + urllib against http://127.0.0.1:8080/healthz (no curl in slim)
# TODO ENTRYPOINT in exec form: python3 is PID 1 (or PID 2 under an init). No shell, no wrapper script.
