// MOVE TO: skills/release-board/app/e2e/board.spec.js
// Criterion 8: 5+ specs. Wait for data-testid="stream-status" to read "complete" (timeout ~20 s) before asserting.
// TODO: KPI tiles: the 8 exact texts
// TODO: board: 6 rows, each row's live / pending / status / alerts exactly as in TASK.md
// TODO: resilience: stream-reconnects >= 1 and kpi-duplicates "6" (the server dropped you 3 times and you recovered)
// TODO: env banner equals process.env.EXPECT_ENV ("Environment: staging" in the first run, "prod" in the second)
// TODO: 375x812: document.documentElement.scrollWidth <= 375 and the 8 tiles share one x position
