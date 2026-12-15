// MOVE TO: skills/release-board/app/src/App.jsx
// Criterion 4.
// TODO: const [state, dispatch] = useReducer(reduce, undefined, initialState)
// TODO: useEffect: connect(window.__CONFIG__?.STREAM_URL ?? '/api/events', { onFrame: f => dispatch(f), onStatus: setStream });
//       return the close function as the cleanup (StrictMode mounts twice in dev: check you don't get 2 streams).
// TODO: layout: EnvBanner, StatusPill, KpiTiles, BoardTable, DeploysChart. Derive rows/summary with useMemo.
