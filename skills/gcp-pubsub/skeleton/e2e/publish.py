"""TODO (criterion 6), runs on the runner with PUBSUB_EMULATOR_HOST and FIRESTORE_EMULATOR_HOST set:
  1. create topic `faults` and PUSH subscription `faults-push` -> http://app:<port>/pubsub/push
  2. publish the decoded `data` of the 33 non-invalid fixture envelopes, in file order, attribute source
  3. poll Firestore (max 60 s) until 28 events are stored
  4. print the per-machine totals, then: e2e: published 33, stored 28, duplicates 5
  5. exit 0 only if the totals equal criterion 2 (exit 1 otherwise)
Where do you get the duplicate count from, if the app only stores? Decide and explain in the README.
"""
