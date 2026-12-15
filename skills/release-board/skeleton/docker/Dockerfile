# MOVE TO: skills/release-board/Dockerfile  (build context: skills/release-board)
# Criterion 6.
# TODO stage build: node:22.<minor>.<patch>-alpine; WORKDIR /src; copy app/package.json + package-lock.json first,
#      npm ci, then copy the rest of app/ and npm run build.
# TODO stage runtime: nginxinc/nginx-unprivileged:<exact version>-alpine (runs as uid 101, listens on 8080)
#      copy dist/ to /usr/share/nginx/html, your nginx.conf to /etc/nginx/conf.d/default.conf,
#      your 40-runtime-config.sh to /docker-entrypoint.d/ (mode 0755). No `RUN npm` or node in this stage.
# TODO: 3 OCI labels (title, source, revision via ARG), EXPOSE 8080, USER 101,
#      HEALTHCHECK with wget (busybox) against /healthz.
