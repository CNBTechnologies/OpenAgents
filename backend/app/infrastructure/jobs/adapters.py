from abc import ABC, abstractmethod
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any, Callable

from celery import Celery


class JobQueueAdapter(ABC):
    @abstractmethod
    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError


class ThreadingQueueAdapter(JobQueueAdapter):
    def __init__(self, max_workers: int = 4) -> None:
        self.pool = ThreadPoolExecutor(max_workers=max_workers)

    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Future:
        return self.pool.submit(fn, *args, **kwargs)


class CeleryQueueAdapter(JobQueueAdapter):
    def __init__(self, broker_url: str) -> None:
        self.celery = Celery("openclaw", broker=broker_url, backend=broker_url)

    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> str:
        task_name = f"runtime.{fn.__name__}"
        self.celery.task(name=task_name)(fn)
        task = self.celery.send_task(task_name, args=args, kwargs=kwargs)
        return task.id
