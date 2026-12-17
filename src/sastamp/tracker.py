import asyncio

from .timer import start, since
from .metrics import _record


class _Tracker:

    def __init__(self, name):
        self.name = name
        self.mode = "SYNC"
        self.elapsed = None
        self.status = None

    def __enter__(self):
        self.mode = "SYNC"
        self.stamp = start()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.elapsed = since(self.stamp)

        if exc_type is None:
            self.status = "SUCCESS"

        elif issubclass(exc_type, asyncio.CancelledError):
            self.status = "CANCELLED"

        else:
            self.status = "FAILED"

        _record(self.name, self.mode, self.elapsed, self.status)

        print(
            f"{self.name} | {self.mode} | "
            f"{self.elapsed:.3f}s | {self.status}"
        )

        return False

    async def __aenter__(self):
        self.__enter__()
        self.mode = "ASYNC"
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return self.__exit__(
            exc_type, exc_value, traceback
        )


def track(name):
    return _Tracker(name)
