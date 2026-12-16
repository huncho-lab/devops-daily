#!/usr/bin/env bash
# MOVE TO: skills/docker-pid1/scripts/cgroup-report.sh   (mode 100755, criterion 6)
# Usage: cgroup-report.sh <container>
# Reads the container's cgroup v2 files from INSIDE the container (docker exec <c> cat /sys/fs/cgroup/<file>).
# TODO set -uo pipefail; no arg or container not running -> usage on stderr, exit 2
# TODO print exactly these key=value lines, in this order:
#   memory_max=<memory.max>              memory_swap_max=<memory.swap.max>
#   memory_current=<memory.current>      oom_kill=<the oom_kill count from memory.events>
#   cpu_max=<cpu.max, e.g. "50000 100000">
#   nr_throttled=<from cpu.stat>         throttled_usec=<from cpu.stat>
#   pids_max=<pids.max>                  pids_current=<pids.current>
# TODO last line "cgroup-report: <container> ok"; exit 1 + "cgroup-report: <container> FAIL: <file>" if a file
#      can't be read
