// MOVE TO: skills/release-board/app/src/lib/board.js
// Pure release-board logic. Criteria 1-2. The exact rules and expected numbers are in
// days/2026-12-15/TASK.md, sections "Event contract" and "Board rules and exact numbers".
//
// Rules for this file:
// - No imports. Plain functions only (React's useReducer will call your reduce()).
// - Never mutate an input (state, frame, list). Return new objects.
// - A "frame" is what the SSE stream delivered: { id: "12", data: "<raw JSON text>" } (both strings).

// TODO: export function parseEvent(id, data)
//       -> new object { id: <number>, type, ts, ...only the fields that type needs }
//       or throw new Error('<field>: <why>') with field one of
//       id | json | type | ts | service | env | version | ok | alert | severity  (checked in that order).

// TODO: export function initialState()
//       -> { lastId: 0, received: 0, duplicates: 0, invalid: 0, applied: 0, orphans: 0,
//            invalidByField: {}, cells: {}, deploys: [], resolvedMinutes: [], firstTs: null, lastTs: null }
//       (you may add fields; keep it JSON-serialisable so tests can compare with toEqual)

// TODO: export function reduce(state, frame)
//       1. received + 1
//       2. id <= lastId -> duplicates + 1, nothing else changes
//       3. lastId = id; parseEvent; invalid -> invalid + 1 and invalidByField[field] + 1
//       4. valid -> applied + 1, firstTs/lastTs, then the per-type rules (deploys, alerts, orphans)

// TODO: export function processFrames(frames) -> frames.reduce(reduce, initialState())

// TODO: export function boardRows(state)
//       -> [{ service, env, live, pending, status, alerts }] sorted by service, then env
//       status: PAGE > DEPLOYING > FAILED > WARN > OK > UNKNOWN (first that applies). alerts: firing names, sorted.

// TODO: export function summary(state)
//       -> { received, duplicates, invalid, applied, orphans, invalidByField,
//            deploys: { total, ok, failed }, changeFailureRatePct, deployDurationMedianS,
//            openAlerts, openPages, mttrMinutes, lastEventTs }

// TODO: export function deploysPerHour(state)
//       -> [{ hour: 'YYYY-MM-DDTHH:00:00Z', ok, failed }] for every hour from firstTs's hour to lastTs's hour.
