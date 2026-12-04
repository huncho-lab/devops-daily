<!-- SKELETON: move to skills/linux-deploy/README.md and write every section yourself (criterion 14). -->
# statusd on a Linux server: provision, deploy, roll back

<!-- TODO workflow status badge for linux-deploy.yml on task/2026-12-04 -->

## What this is
<!-- TODO 3–4 sentences in your own words: what runs where, who calls whom -->

## Diagram
<!-- TODO Mermaid: client → nginx :8080 → statusd 127.0.0.1:8081 → /opt/statusd/shared; deploy.sh switching current -->

## Server layout
<!-- TODO the real `sudo tree -pug /opt/statusd` (or ls -la) output from a CI run, plus /etc/statusd -->

## How to run (CI and on a real VM)
<!-- TODO install, deploy, rollback, smoke commands -->

## Hardening table
<!-- TODO | directive | what it blocks | why statusd doesn't need it | — one row per line in [Service] you added,
     plus the systemd-analyze security exposure before (no hardening) and after -->

## nginx choices
<!-- TODO why loopback-only upstream, why short timeouts, what server_tokens off hides -->

## Drill results (3 runs)
<!-- TODO table: run link | deploy 1.0.0 s | 1.1.0 s | crash drill exit + rolled back to | unhealthy drill exit + rolled back to
     | restart after kill -9 (s) | non-200 during deploy (n / total) | exposure -->

## Downtime: why it isn't zero (yet)
<!-- TODO explain what happens between "restart" and "healthy", and one way to get to 0 (you may try it as a stretch) -->

## What I learned
<!-- TODO 3 bullets in your own words -->
