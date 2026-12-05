// MOVE TO: skills/slo-console/app/playwright.config.js
// Criterion 11.
//
// TODO: import { defineConfig, devices } from '@playwright/test'.
// TODO: testDir './e2e', retries 0, reporter html (open: 'never') + list, use.baseURL 'http://127.0.0.1:4173',
//       trace 'retain-on-failure', screenshot 'only-on-failure'.
// TODO: projects: chromium only.
// TODO: webServer: an ARRAY of two:
//       1) the API: python3 ../api/server.py with env CHAOS_EVERY=3, url http://127.0.0.1:8787/api/health
//       2) the build: npm run preview -- --port 4173 --strictPort, url http://127.0.0.1:4173
//       both with reuseExistingServer: !process.env.CI and a timeout.
