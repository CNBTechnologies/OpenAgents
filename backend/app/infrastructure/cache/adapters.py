from abc import ABC, abstractmethod

from redis import Redis


class CacheAdapter(ABC):
    @abstractmethod
    def get(self, key: str) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def set(self, key: str, value: str, ttl: int = 60) -> None:
        raise NotImplementedError


class NoCacheAdapter(CacheAdapter):
    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self._store.get(key)

    def set(self, key: str, value: str, ttl: int = 60) -> None:
        self._store[key] = value


class RedisCacheAdapter(CacheAdapter):
    def __init__(self, url: str) -> None:
        self.client = Redis.from_url(url, decode_responses=True)

    def get(self, key: str) -> str | None:
        return self.client.get(key)

    def set(self, key: str, value: str, ttl: int = 60) -> None:
        self.client.set(name=key, value=value, ex=ttl)
