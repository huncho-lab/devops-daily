// MOVE TO: skills/slo-console/app/src/lib/slo.js
// Pure SLO maths for the console. Criteria 1-4. The exact rules and expected numbers are in
// days/2026-12-05/TASK.md, section "Data, rules and exact numbers (spec)".
//
// Rules for this file:
// - No imports (no React, no Axios, no date libraries). Plain functions only.
// - Never mutate an input array or object (return new ones).
// - UTC only. A bucket's ts is its START; a bucket covers [ts, ts + 5 min).
// - Round once, at the end, with round(x, n).

// TODO: export function round(x, n) -> Math.round(x * 10**n) / 10**n

// TODO: export function windowBuckets(buckets, windowMinutes)
//       end = last bucket ts + 5 min; keep ts >= end - window. [] -> [].

// TODO: export function summarize(buckets, sloTarget)
//       -> { requests, errors, availabilityPct, allowedErrors, budgetConsumedPct, budgetRemainingPct, verdict }
//       verdict: 'BREACHED' (> 100) | 'AT RISK' (>= 50) | 'OK' | 'NO DATA' (0 requests).

// TODO: export function burnRate(buckets, sloTarget, endIso, windowMinutes)
//       buckets with end - window <= ts < end; (errors/requests) / ((100 - slo)/100), 2 decimals; null if no requests.

// TODO: export function firstPage(buckets, sloTarget, opts)
//       opts default { longMin: 60, shortMin: 5, threshold: 14.4 }; first bucket END where both burns >= threshold,
//       as 'YYYY-MM-DDTHH:MM:SSZ', else null.

// TODO: export function latencySummary(buckets, latencySloMs)
//       -> { worstP95Ms, bucketsOver, compliancePct }; skip p95_ms === null.

// TODO: export function errorRateSeries(buckets)
//       -> [{ ts, pct }]; pct null when requests === 0 (a gap, not a zero).

// TODO: export function suspectDeploys(deploys, buckets, sloTarget, opts)
//       opts default { lookaheadMin: 15, threshold: 10 }; buckets with deployed_at <= ts < deployed_at + lookahead;
//       -> [{ ...deploy, burn, suspect }] in input order; no requests in that span -> burn null, suspect null.
