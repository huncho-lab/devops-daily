// MOVE TO: skills/release-board/app/src/lib/board.test.js
// Criterion 2: 12+ tests on the REAL fixtures. Load them with:
//   import recording from '../../../fixtures/recording.json'   (69 frames, as a browser received them)
//   events.jsonl is plain text: read it with node:fs in the test (readFileSync + split('\n')).
//
// TODO: parseEvent: the 7 invalid lines of the recording -> the 7 field prefixes of TASK.md
// TODO: parseEvent: the extra cases of criterion 1 (id "0", "01", "abc"; ts 2026-02-30T10:00:00Z; version "1.2";
//       alert "apiDown"; ok "true"; heartbeat with extra keys -> only { id, type, ts })
// TODO: processFrames(recording): summary() exactly, boardRows() exactly (6 rows), deploysPerHour() exactly
// TODO: events.jsonl as frames with ids 1..63 -> duplicates 0, applied 56 (same board as the recording)
// TODO: incremental: reduce frame by frame in two halves === processFrames(all)
// TODO: no mutation: deep-freeze the recording (and a state) and run everything again
// TODO: [] -> received 0, rows [], deploysPerHour [], changeFailureRatePct null, mttrMinutes null
