"""MOVE TO: skills/docker-pid1/tests/test_doctor.py   (criterion 2)

TODO: 12+ unittest tests (stdlib unittest or pytest, your choice; pin pytest with == if you use it). Ideas, all required:
  - the full fixture report == the 10 lines + summary in the brief, exactly (compare lists of strings)
  - exit_reason table: 0, 1, 125, 126, 127, 137 with and without OOM, 139, 143, 130, 255, and status running
  - pid1 rules: shell form, wrapper script with and without a path, Init true hides both, empty argv
  - healthcheck: missing, Test ["NONE"], present; and the 'only when running or restarting by policy' rule
  - runs-as-root: "", "root", "0", "0:0", "root:root" vs "10001", "1000:1000", "nobody"
  - limits: PidsLimit null / 0 / -1 / 64; NanoCpus vs CpuQuota
  - load(): a single object, an empty array, bad JSON, a number, a container without State -> ValueError
  - main(): exit codes 2 (fixture), 1 (only warn), 0 (clean), 3 (bad input / no argument); --format json parses
  - findings() does not mutate its input (deepcopy before, compare after)
"""
