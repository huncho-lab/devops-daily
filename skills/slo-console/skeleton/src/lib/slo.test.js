// MOVE TO: skills/slo-console/app/src/lib/slo.test.js
// Vitest tests for slo.js. Criteria 2-4: 12+ tests, all against the REAL fixtures.
//
// TODO: import { describe, it, expect } from 'vitest' and the 8 functions from './slo.js'.
// TODO: import the fixtures as JSON (metrics.json, services.json, deploys.json in skills/slo-console/fixtures/).
//       Count the ../ from app/src/lib/ carefully.
//
// TODO (criterion 2): summarize + windowBuckets: one test per row of the spec table
//       (checkout 6h, checkout 1h, catalog 6h, catalog 1h, search 6h), a 0-request input -> 'NO DATA',
//       windowBuckets([], 60) -> [].
// TODO (criterion 3): burnRate (the 6 spec values + null for an empty window); firstPage for all 3 services;
//       firstPage(checkout, 99.5, { threshold: 20 }) -> null.
// TODO (criterion 4): latencySummary for the 4 spec cases; errorRateSeries (length, first three, max, catalog gap);
//       suspectDeploys for checkout (only 1.8.0, burn 43.29, the 8 old deploys null) and catalog/search.
// TODO (criterion 4): a no-mutation test: structuredClone the inputs, call every function, expect inputs toEqual the clones.
