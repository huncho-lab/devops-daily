// MOVE TO: skills/slo-console/app/src/lib/api.js
// Resilient Axios client for slo-api. Criteria 5-6. Contract: TASK.md, "api.js contract".
//
// TODO: import axios.
//
// TODO: export function createClient({ baseURL = '/api', timeout = 3000, retries = 3, baseDelayMs = 250, onRetry, adapter } = {})
//   - one axios.create({ baseURL, timeout, adapter }) instance
//   - return an object with getJson(path, { params, signal })
//
// TODO: getJson retry policy
//   - retryable: network error, timeout, HTTP 502 / 503 / 504
//   - NOT retryable: any other HTTP status (400, 404, 500, ...), a cancelled request
//   - wait: Retry-After header (seconds) * 1000 if present, else baseDelayMs * 2 ** (attempt - 1)
//   - call onRetry({ attempt, status, delayMs }) before waiting
//   - the wait must stop early (reject) if the signal aborts
//   - give up after `retries` retries: throw new Error(`GET ${path} failed after ${attempts} attempts: ${status or code}`)
//   - non-retryable HTTP error: throw at once, include the server's { error } text in the message
//
// TODO: export async function fetchServices(client)                         -> services array
// TODO: export async function fetchMetrics(client, service, { signal })      -> buckets array
// TODO: export async function fetchAllDeploys(client, service, { limit = 10, signal } = {})
//   - follow next_cursor until null, concatenate in order; throw after 20 pages (loop guard)
