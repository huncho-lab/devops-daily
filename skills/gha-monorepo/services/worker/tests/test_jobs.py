from worker.jobs import plan_jobs


def test_dedupes_by_slug():
    assert plan_jobs(["Oil change", "oil-change", "OIL CHANGE!"]) == ["oil-change"]


def test_sorted():
    assert plan_jobs(["b job", "a job"]) == ["a-job", "b-job"]


def test_empty():
    assert plan_jobs([]) == []
