#!/usr/bin/env python3
"""Drill release (GIVEN, don't edit): a bad build that dies at startup.

Deploy it with your deploy.sh as version 1.2.0. The health gate must fail and
deploy.sh must roll back automatically. Look at `journalctl -u statusd` to see
what the crash looks like to an on-call admin.
"""
import sys

print("statusd 1.2.0: FATAL config error: STATUSD_FEATURE_FLAGS is not valid JSON", file=sys.stderr, flush=True)
sys.exit(3)
