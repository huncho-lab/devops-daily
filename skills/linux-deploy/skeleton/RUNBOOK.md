<!-- SKELETON: move to skills/linux-deploy/RUNBOOK.md and write it yourself (criterion 14).
     Write it for a colleague who has never seen this server and gets paged at 3 a.m. -->
# statusd runbook

## Deploy a new version
<!-- TODO exact command, what "OK" looks like, where the log line goes -->

## Roll back
<!-- TODO exact command; how rollback.sh decides which release is "previous" and why -->

## Where things are
<!-- TODO code, config, state, unit, nginx site, deploy.log, journald, nginx access/error logs -->

## "statusd won't start" — triage in 5 commands
<!-- TODO 5 commands in order with what each tells you (systemctl status, journalctl -u … -n, …) -->

## Crash loop and start limits
<!-- TODO what StartLimitBurst/IntervalSec do, how to recognise "start request repeated too quickly",
     and the command to clear it (systemctl reset-failed) -->

## 502 from nginx
<!-- TODO what $upstream_status shows, how to tell "app down" from "app slow" -->
