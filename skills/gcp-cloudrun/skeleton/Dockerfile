# Move to: skills/gcp-cloudrun/Dockerfile. You write every line. Spec: criterion 10.
#
# TODO: base image python:3.12.<patch>-slim (pinned patch tag, never "latest" or bare "3.12")
# TODO: PYTHONDONTWRITEBYTECODE / PYTHONUNBUFFERED, pip install --no-cache-dir -r requirements.txt
#       (copy requirements.txt BEFORE src/ so the dependency layer is cached)
# TODO: copy only src/ ; create and switch to a non-root user (uid 10001)
# TODO: ENV PORT=8080, EXPOSE 8080, FLAGS_BACKEND default memory
# TODO: start gunicorn on :$PORT with the factory 'flagsvc.app:create_app()'
#       (Cloud Run sets $PORT; exec-form CMD does not expand variables, see the Cloud Run Python quickstart)
