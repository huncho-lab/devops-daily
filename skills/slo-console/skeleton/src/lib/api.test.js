// MOVE TO: skills/slo-console/app/src/lib/api.test.js
// Vitest tests for api.js. Criteria 5-6: 8+ tests, NO real network, NO running server.
//
// TODO: build a fake adapter: an async function (config) => response, driven by a list of planned
//       results per call (e.g. [503, 503, 200]); count the calls; record config.params for the cursor test.
//       HTTP errors: reject with an AxiosError carrying a response; network errors: AxiosError code 'ERR_NETWORK'.
// TODO: vi.useFakeTimers() + vi.advanceTimersByTimeAsync so backoff waits don't slow the tests down.
//
// TODO tests (criterion 5):
//   - 503, 503, 200 -> resolves with data, 3 calls, onRetry delays [250, 500]
//   - 503 with Retry-After: 1, then 200 -> delay 1000
//   - network error, then 200 -> resolves
//   - 503 x4 -> rejects with 'GET /services failed after 4 attempts: 503'
//   - 404 -> 1 call, rejects; 500 -> 1 call, rejects
//   - aborted signal -> rejects, no retry
// TODO tests (criterion 6):
//   - fetchAllDeploys with 2 pages -> concatenation in order, cursor from page 1 sent on call 2
//   - a fake that always returns next_cursor -> throws after 20 pages
