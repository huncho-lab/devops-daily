# GIVEN (naive): don't edit. It works, but it has the classic PID 1 problems you fix today.
# Build from skills/docker-pid1:   docker build -f naive/Dockerfile -t jobd:naive .
FROM python:3.12-slim
WORKDIR /app
COPY app/jobd.py /app/jobd.py
COPY naive/start.sh /start.sh
RUN mkdir -p /data
EXPOSE 8080
CMD /start.sh
