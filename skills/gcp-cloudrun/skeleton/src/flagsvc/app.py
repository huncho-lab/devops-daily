"""Flask app factory. Spec: "API contract" in days/2026-12-01/TASK.md. Graded by criteria 5-7.

Move to: skills/gcp-cloudrun/src/flagsvc/app.py (then delete this skeleton). You write every line.
Run locally:   PYTHONPATH=src flask --app 'flagsvc.app:create_app()' run --port 8080
In the image:  gunicorn ... 'flagsvc.app:create_app()'
"""

# TODO: imports (flask, your logic + repo modules)


def create_app(repo=None):
    """TODO: build the Flask app. If repo is None use repo_from_env().

    Routes: GET /healthz, GET /flags, GET /flags/<key>, PUT /flags/<key>,
            POST /evaluate, POST /flags/<key>/report
    Every error is JSON {"error": "<field>: <why>"} with the status code from the brief.
    """
    raise NotImplementedError
