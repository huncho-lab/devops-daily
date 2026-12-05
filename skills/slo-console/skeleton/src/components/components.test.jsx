// MOVE TO: skills/slo-console/app/src/components/components.test.jsx
// Criterion 9: 3+ component tests with @testing-library/react.
//
// TODO: // @vitest-environment jsdom   (first line), and import '@testing-library/jest-dom/vitest'.
// TODO: vi.mock('react-chartjs-2', ...) so no canvas is needed (see TASK.md unstick table).
// TODO: KpiTiles with the checkout 6h values -> exact texts for the 5 testids + first-page.
// TODO: DeployTable with suspectDeploys(checkout deploys, checkout buckets, 99.5) -> 13 rows, 1 suspect inside the 1.8.0 row
//       (within(row) is handy).
// TODO: StatusBanner in the retrying state shows "Retrying (2/3)…"; in the error state a click on the
//       "Retry" button (getByRole('button', { name: 'Retry' })) calls onRetry exactly once.
