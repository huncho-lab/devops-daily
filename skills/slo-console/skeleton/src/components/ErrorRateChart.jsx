// MOVE TO: skills/slo-console/app/src/components/ErrorRateChart.jsx
// Criteria 7 and 10.
//
// TODO: import { Line } from 'react-chartjs-2' and register ONLY what you use with ChartJS.register(...)
//       (no 'chart.js/auto').
// TODO: dataset 1: errorRateSeries(buckets) as a line (null = gap, keep spanGaps false).
// TODO: dataset 2: a dashed horizontal line at the allowed error % (100 - sloTarget).
// TODO: mark the deploys whose deployed_at falls inside the shown buckets (e.g. a scatter dataset), label = version.
// TODO: role="img" and an aria-label stating the max error rate and the allowed %.
// TODO: x labels in UTC HH:MM.
