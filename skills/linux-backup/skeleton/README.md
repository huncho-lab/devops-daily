# linux-backup: backups you can restore (TODO: your own words in every section)

TODO: workflow badge

## What this is
TODO: 3-4 sentences. What is backed up, how often, where it goes, how you know it works.

## How it works
TODO: Mermaid diagram: timer -> service -> backup.sh (snapshot -> verify -> archive -> checksum -> prune) and the OnFailure alert path.

## Why `cp` is not a backup
TODO: the naive-cp drill result from your run (rows vs live) and why WAL mode makes it worse.

## Retention policy
TODO: table: rule, value, what it keeps. Then: what would 4 backups on one day leave without --last? Why?

## Drill results
TODO: table with run links: naive cp, tamper, lock, keep-last, alert, logrotate, disaster (RTO s / RPO s / rows lost).

## RPO and RTO
TODO: your numbers, and what you'd change to make each smaller (and what that costs).

## systemd timer vs cron
TODO: 4+ differences that matter on a real server (Persistent, logs, OnFailure, RandomizedDelaySec, ...).

## How to run
TODO

## What I learned
1. TODO
2. TODO
3. TODO
