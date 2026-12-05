// MOVE TO: skills/slo-console/app/src/components/KpiTiles.jsx
// Criterion 7/9. Props: whatever you decide (e.g. summary, burn1h, latency, firstPage).
//
// TODO: render 5 tiles + the first-page line with these data-testids and EXACT texts (see TASK.md "UI contract"):
//   kpi-availability "98.206%" | kpi-budget "358.8%" | kpi-verdict "BREACHED" | kpi-burn "0.47x" | kpi-p95 "905 ms"
//   first-page "2026-12-01T15:00:00Z" or "none"
// TODO: null values render as "–", never "null" or "NaN".
// TODO: the verdict gets a colour class (ok / at-risk / breached), but the text alone must carry the meaning.
