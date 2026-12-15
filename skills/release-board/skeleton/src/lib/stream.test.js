// MOVE TO: skills/release-board/app/src/lib/stream.test.js
// Criterion 3: 6+ tests with a FakeEventSource you write here (no network, no real EventSource in jsdom).
// The fake needs: constructor(url), readyState, addEventListener(type, fn), close(), and helpers
// your tests call: emitOpen(), emitMessage(id, data), emitError(readyState), emitNamed('end', data).
//
// TODO: 'connecting' first, then 'live' on open
// TODO: messages -> onFrame({ id, data }) in order, ids as strings
// TODO: error while CONNECTING -> 'reconnecting' with reconnects 1, then 2 ...
// TODO: error while CLOSED -> 'error'
// TODO: 'end' -> close() called once, status 'complete'
// TODO: the returned function closes the source
