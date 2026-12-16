# Fixtures (given, don't edit)

`containers.json` is what `docker container inspect` prints for 10 containers (a JSON array), trimmed to the
fields the doctor needs but keeping Docker's real shape and names: `Name` (with the leading `/`), `State`
(`Status`, `ExitCode`, `OOMKilled`, `Health`), `RestartCount`, `Config` (`Entrypoint`, `Cmd`, `User`,
`Healthcheck`, `StopSignal`) and `HostConfig` (`Init`, `Memory`, `NanoCpus`, `CpuQuota`, `PidsLimit`,
`RestartPolicy`). Units are Docker's: memory in bytes, `NanoCpus` in 1e-9 CPUs, `CpuQuota`/`CpuPeriod` in µs.

Things that are on purpose: a shell-form `Cmd` (`["/bin/sh", "-c", ...]`), entrypoint scripts with and without a
path, `Healthcheck.Test == ["NONE"]` (a healthcheck switched off), `PidsLimit` as `null`, `0` and `-1`,
`User` as `""`, `"root"`, `"0:0"` and `"1000:1000"`, a container that is `restarting`, and one whose
`HostConfig` has no `Init` key at all.

You can produce the same shape yourself: `docker inspect <container> > my.json`.
