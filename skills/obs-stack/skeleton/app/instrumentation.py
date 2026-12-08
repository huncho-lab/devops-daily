# MOVE TO: skills/obs-stack/app/instrumentation.py  (criteria 1-3)
# Stdlib only (threading). No prometheus_client: you write the text exposition format yourself.
# app.py calls exactly these 5 methods on the module-level REGISTRY; tests create fresh Registry() objects.
#
# TODO: BUCKETS = the 6 finite upper bounds 0.05, 0.1, 0.25, 0.5, 1, 2.5 (plus +Inf in the output)
# TODO: class Registry, all state guarded by ONE threading.Lock (app.py serves requests on many threads)


class Registry:
    def set_info(self, version):
        """TODO: remember the version for app_info{version="..."} 1 (no app_info lines until this is called)."""
        raise NotImplementedError

    def observe_request(self, method, route, status, seconds):
        """TODO: +1 on http_requests_total{method,route,status}; add `seconds` to the
        http_request_duration_seconds histogram {method,route}: every bucket whose bound >= seconds,
        plus _sum and _count. Buckets are cumulative (le = "less than or equal")."""
        raise NotImplementedError

    def order_created(self):
        """TODO: +1 on orders_created_total."""
        raise NotImplementedError

    def set_chaos(self, error_ratio, latency_seconds):
        """TODO: set the gauges chaos_error_ratio and chaos_latency_seconds (both start at 0.0)."""
        raise NotImplementedError

    def render(self):
        """TODO: return the exposition text, byte-for-byte as specified in the brief's
        'Exposition contract' (fixtures/expected-metrics.txt is the worked example)."""
        raise NotImplementedError


REGISTRY = Registry()
