#!/bin/sh
# GIVEN (naive): a typical wrapper script. Don't edit; your Dockerfile replaces it.
echo "starting jobd $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 /app/jobd.py
echo "jobd exited with $?"
