from collections import defaultdict
from time import time

from fastapi import HTTPException


class RateLimiter:
    def __init__(self, max_calls: int, interval: int = 60) -> None:
        self.max_calls = max_calls
        self.interval = interval
        self.calls: dict[str, list[float]] = defaultdict(list)

    def enforce(self, key: str) -> None:
        now = time()
        bucket = [t for t in self.calls[key] if now - t < self.interval]
        if len(bucket) >= self.max_calls:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        bucket.append(now)
        self.calls[key] = bucket


def require_role(required_role: str, current_role: str) -> None:
    hierarchy = {"viewer": 1, "operator": 2, "admin": 3}
    if hierarchy.get(current_role, 0) < hierarchy.get(required_role, 99):
        raise HTTPException(status_code=403, detail="Insufficient role")
