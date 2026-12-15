// MOVE TO: skills/release-board/app/playwright.config.js
// Criterion 8. Playwright runs against the CONTAINER, not vite preview.
// TODO: testDir 'e2e', chromium only, retries 0, use.baseURL = process.env.BASE_URL ?? 'http://127.0.0.1:8080',
//       trace + screenshot on failure, reporter [['list'], ['html', { open: 'never' }]]. No webServer block.
