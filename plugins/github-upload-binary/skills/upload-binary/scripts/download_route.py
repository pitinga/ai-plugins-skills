"""Choose an approved download route without fabricating host capabilities.

This policy does not implement a byte bridge or dispatch a workflow.
"""
from upload_binary import Blocked, MAX_FILE

DEFAULT_DIRECT_TARGET = 5_000_000


def select_route(size, *, direct_available, qualified_bytes=None,
                 direct_target=DEFAULT_DIRECT_TARGET, fallback_authorized=False,
                 prior_status=None):
    if type(size) is not int or not 0 <= size <= MAX_FILE:
        raise Blocked("BLOCKED_SIZE", "File outside helper limits")
    if type(direct_target) is not int or not 0 <= direct_target <= MAX_FILE:
        raise Blocked("BLOCKED_POLICY", "Invalid direct target")
    if qualified_bytes is not None and (
        type(qualified_bytes) is not int or not 0 <= qualified_bytes <= MAX_FILE
    ):
        raise Blocked("BLOCKED_POLICY", "Invalid qualified direct ceiling")
    if prior_status not in (None, "BLOCKED_TRANSPORT", "BLOCKED_SIZE"):
        raise Blocked(prior_status, "Unsafe to retry via another transport")
    if (prior_status is None and direct_available is True
            and qualified_bytes is not None and size <= min(qualified_bytes, direct_target)):
        return "DIRECT"
    if fallback_authorized is True:
        return "ACTIONS_FALLBACK"
    raise Blocked("BLOCKED_TRANSPORT",
                  "No qualified direct route or authorized fallback")
