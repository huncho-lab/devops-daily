// MOVE TO: skills/slo-console/app/e2e/console.spec.js
// Criterion 11: 5+ tests. Use getByTestId / getByRole and toHaveText / toHaveCount (they auto-wait).
//
// TODO (a) '/?service=checkout&window=6h': the 5 KPI texts + first-page, 13 deploy-row, 1 suspect.
// TODO (b) '/?service=catalog&window=1h': the catalog texts from TASK.md, 7 deploy-row, 0 suspect.
// TODO (c) count responses with status 503 (page.on('response')) during a checkout load: >= 1, and the KPIs are
//          still exactly right. Print the count (console.log) so CI can put it in the summary (criterion 13).
// TODO (d) page.route('**/api/**', r => r.abort()) -> status-banner shows the error + a Retry button;
//          page.unroute(...), click Retry -> kpi-availability appears.
// TODO (e) viewport 375x812: document.documentElement.scrollWidth <= 375, and the first two KPI tiles share
//          the same x (boundingBox) = one column.
