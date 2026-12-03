# SKELETON: move to skills/gha-release/Dockerfile and write it yourself.
# Docs: https://docs.docker.com/reference/dockerfile/
#       https://github.com/opencontainers/image-spec/blob/main/annotations.md (OCI label keys)
#
# TODO FROM python:3.12.<patch>-slim   (an exact patch version, never :latest or bare 3.12)
#      (C2 scan drill: you will TEMPORARILY switch to an old patch, see TASK.md criterion 7)
# TODO ARG APP_VERSION=dev and ARG GIT_SHA=unknown, passed on as ENV so app/server.py can read them
# TODO LABEL the OCI keys: org.opencontainers.image.source (https://github.com/huncho-lab/devops-daily),
#      .revision (GIT_SHA), .version (APP_VERSION), .title, .description
#      (in C2 docker/metadata-action can add most of these for you; .source must exist either way,
#       it is what links the GHCR package to this repo)
# TODO ENV PYTHONDONTWRITEBYTECODE / PYTHONUNBUFFERED (look up what they do, say why in README)
# TODO create a user with uid 10001 (no login shell, no home needed) and run as it: USER 10001
# TODO WORKDIR, COPY only app/server.py (not the tests), owned by root, readable by the user
# TODO EXPOSE 8080
# TODO HEALTHCHECK on /healthz using python3 (the slim image has no curl)
# TODO CMD in exec form (JSON array)
