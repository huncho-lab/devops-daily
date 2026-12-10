# TODO: you write this script. The contract (parameters, output lines, exit codes) is in
# days/2026-12-10/TASK.md.
#
# TODO 1: param block: Version, PackagePath, Sha256, TargetRoot, Port (8090), TimeoutSec (15)
# TODO 2: validate everything before changing anything (exit 2)
# TODO 3: already active and healthy? Say so and stop (exit 0)
# TODO 4: unpack to releases/<version>, stop the old process, start the new one
# TODO 5: gate: /healthz is 200 AND /version is the version you asked for, within TimeoutSec
# TODO 6: pass: write state.json and deploy.log (exit 0)
# TODO 7: fail: stop the new one, bring the previous version back, check it, log it (exit 1)
