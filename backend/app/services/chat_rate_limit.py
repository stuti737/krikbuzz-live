import time
from collections import defaultdict, deque

message_timestamps = defaultdict(deque)

MAX_MESSAGES = 5
TIME_WINDOW = 10


def check_rate_limit(user_id: int) -> bool:
    now = time.monotonic()
    timestamps = message_timestamps[user_id]

    while timestamps and now - timestamps[0] >= TIME_WINDOW:
        timestamps.popleft()

    if len(timestamps) >= MAX_MESSAGES:
        return False

    timestamps.append(now)
    return True