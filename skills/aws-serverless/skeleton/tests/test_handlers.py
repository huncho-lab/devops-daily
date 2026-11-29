# SKELETON: move to skills/aws-serverless/tests/test_handlers.py and replace every TODO with your own tests.
# Every test here runs under moto (via your conftest fixtures). Expected results: TASK.md criteria 5-8.

# TODO imports


# TODO create: events/post-deployment.json -> 201, JSON content type, 36-char id, item stored with the right sk

# TODO create: isBase64Encoded body works the same

# TODO create: each bad input from criterion 6 -> 400, error starts with the field, table still empty

# TODO list: checkout prod limit 5 -> exactly 1.7.3, 1.7.2, 1.6.8, 1.6.7, 1.6.6

# TODO list: no env, no limit -> 20 items, first three 1.7.3, 1.7.2, 1.7.1, last 1.5.4

# TODO list: limit 0 / 101 / abc and env qa -> 400

# TODO stats: events/get-stats.json -> 200 and the criterion-3 numbers + service/env/from/to

# TODO stats: env defaults to prod; missing from/to, 2026-11-31, from > to, > 92 days -> 400
