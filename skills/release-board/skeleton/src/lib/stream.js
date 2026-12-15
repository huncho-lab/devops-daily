// MOVE TO: skills/release-board/app/src/lib/stream.js
// Criterion 3. The only file that touches EventSource.
//
// TODO: export function connect(url, { onFrame, onStatus }, { EventSourceImpl = globalThis.EventSource } = {})
//   - new EventSourceImpl(url)
//   - 'open'    -> onStatus({ status: 'live', reconnects, lastId })
//   - 'message' -> onFrame({ id: e.lastEventId, data: e.data }); remember lastId
//   - 'error'   -> readyState CONNECTING (0): reconnects + 1, onStatus({ status: 'reconnecting', ... })
//                  readyState CLOSED (2):     onStatus({ status: 'error', ... })
//   - 'end' (a named event!) -> close the source, onStatus({ status: 'complete', ... })
//   - call onStatus({ status: 'connecting', reconnects: 0, lastId: null }) right away
//   - return a function that closes the source (React's useEffect cleanup calls it)
// Why no manual Last-Event-ID: the browser sends it by itself when it reconnects. Read the spec link in TASK.md.
