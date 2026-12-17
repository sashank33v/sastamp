import asyncio
from inspect import isawaitable

from .timer import start, since
from .metrics import _record


async def gather(*awaitables, return_exceptions=False):
    loop = asyncio.get_running_loop()

    for awaitable in awaitables:
        if not isawaitable(awaitable):
            raise TypeError(
                "SaStamp gather requires awaitable objects"
            )

        if asyncio.isfuture(awaitable):
            if awaitable.get_loop() is not loop:
                raise ValueError(
                    "Future belongs to a different event loop"
                )

    overall = start()

    tasks = []
    scheduled = {}
    records = {}
    statuses = {}

    def record(task):
        if task in statuses:
            return

        name, stamp = records[task]
        elapsed = since(stamp)

        if task.cancelled():
            status = "CANCELLED"
        elif task.exception() is not None:
            status = "FAILED"
        else:
            status = "SUCCESS"

        statuses[task] = status
        _record(name, "CONCURRENT", elapsed, status)

        print(f"{name} | {elapsed:.3f}s | {status}")

    for awaitable in awaitables:
        key = id(awaitable)

        if key not in scheduled:
            stamp = start()

            name = getattr(
                awaitable,
                "__qualname__",
                type(awaitable).__name__
            )

            task = asyncio.ensure_future(awaitable)
            scheduled[key] = task
            records[task] = (name, stamp)

            task.add_done_callback(record)

        tasks.append(scheduled[key])

    try:
        return await asyncio.gather(
            *tasks,
            return_exceptions=return_exceptions
        )

    finally:
        elapsed = since(overall)

        for task in records:
            if task.done():
                record(task)

        print("\n--- SaStamp Concurrent Report ---")
        print(f"Total tasks      : {len(records)}")
        print(f"Successful tasks : {list(statuses.values()).count('SUCCESS')}")
        print(f"Failed tasks     : {list(statuses.values()).count('FAILED')}")
        print(f"Cancelled tasks  : {list(statuses.values()).count('CANCELLED')}")
        print(f"Pending tasks    : {len(records) - len(statuses)}")
        print(f"Total duration   : {elapsed:.3f}s")
