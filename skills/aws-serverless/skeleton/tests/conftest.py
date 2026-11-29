# SKELETON: move to skills/aws-serverless/tests/conftest.py and replace every TODO with your own code.

# TODO imports (json, os, pathlib, sys, pytest, boto3, moto.mock_aws)

# TODO make src/deployments importable (e.g. insert its path into sys.path) so tests can `import app` / `import logic`

# TODO FIXTURES = path to ../fixtures


# TODO fixture `aws_env` (autouse is fine): set fake AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY / AWS_SESSION_TOKEN,
#      AWS_DEFAULT_REGION=eu-central-1 and TABLE_NAME via monkeypatch, so nothing can reach real AWS


# TODO fixture `ddb_table`: inside `with mock_aws():` create the table with the SAME key schema as template.yaml
#      (service HASH, sk RANGE, both S, PAY_PER_REQUEST) and yield it


# TODO fixture `seeded_table`: ddb_table + all 54 records from fixtures/deployments.json
#      (each item needs sk = deployed_at + "#" + id)


# TODO fixture/helper `load_event(name)`: return a fresh dict from fixtures/events/<name> so tests can tweak it safely
