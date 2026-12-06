# GIVEN FILE, DON'T EDIT (criterion 14 checks its sha256).
# The "it works on my machine" Dockerfile a teammate shipped. It builds and runs, and
# criterion 3 asks you to measure exactly how bad it is. Build it from the repo root with:
#   docker build -f skills/docker-slim/naive/Dockerfile -t notesd:naive skills/docker-slim/app
FROM golang:1.24

# A "secret" baked in at build time. Find it later with `docker history --no-trunc`
# and `docker run --rm notesd:naive env`. This is the anti-pattern you are replacing.
ARG API_TOKEN=naive-demo-token-do-not-ship
ENV API_TOKEN=$API_TOKEN

WORKDIR /src
COPY . .
RUN go mod download
RUN go build -o /usr/local/bin/notesd .
RUN mkdir -p /data /run/secrets && echo "$API_TOKEN" > /run/secrets/api_token

EXPOSE 8080
CMD notesd
