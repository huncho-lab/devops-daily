// MOVE TO: skills/slo-console/app/src/App.jsx (replace Vite's demo App.jsx)
// Criteria 7 and 8.
//
// TODO: read ?service= and ?window= on load (URLSearchParams); invalid -> 'checkout' / '6h'.
// TODO: on change, update state AND the URL with history.replaceState (no reload).
// TODO: one createClient(...) with an onRetry that feeds the StatusBanner "Retrying (n/3)…" state.
// TODO: useEffect keyed on service (+ a reload counter for the Retry button):
//       new AbortController(); fetch services (once), metrics and ALL deploys for the service with the signal;
//       return () => controller.abort(); ignore cancelled errors; never let an old response overwrite new state.
// TODO: derive everything with slo.js: windowBuckets(metrics, 60 or 360) for the KPIs and charts,
//       burnRate(all buckets, slo, dataEnd, 60) for kpi-burn, firstPage(all buckets, slo) for first-page,
//       suspectDeploys(deploys, all buckets, slo) for the table.
// TODO: layout: header (title + ServicePicker), StatusBanner, KpiTiles, the 2 charts, DeployTable.
