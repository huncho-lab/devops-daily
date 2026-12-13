"""Job planner (given, don't edit). Depends on libs/common."""
from common.text import slugify


def plan_jobs(titles: list[str]) -> list[str]:
    """Deduplicate titles by slug and return the slugs sorted."""
    return sorted({slugify(t) for t in titles})
