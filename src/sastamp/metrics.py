from collections import deque
from dataclasses import dataclass
from threading import Lock
from statistics import fmean
from math import ceil


MAX_RECORDS = 10_000

_records = deque(maxlen=MAX_RECORDS)
_lock = Lock()


@dataclass(frozen=True)
class Record:
    name: str
    mode: str
    duration: float
    status: str


def _record(name, mode, duration, status):
    item = Record(str(name), mode, duration, status)

    with _lock:
        _records.append(item)


def _snapshot():
    with _lock:
        return list(_records)


def _summarize(records):
    durations = sorted(r.duration for r in records)

    count = len(records)

    success = sum(r.status == "SUCCESS" for r in records)
    failed = sum(r.status == "FAILED" for r in records)
    cancelled = sum(r.status == "CANCELLED" for r in records)

    p95_index = ceil(count * 0.95) - 1

    return {
        "count": count,
        "success": success,
        "failed": failed,
        "cancelled": cancelled,
        "success_rate": success / count * 100,
        "avg_seconds": fmean(durations),
        "min_seconds": durations[0],
        "max_seconds": durations[-1],
        "p95_seconds": durations[p95_index],
    }


def stats(name=None):
    groups = {}

    for record in _snapshot():
        groups.setdefault(record.name, []).append(record)

    if name is not None:
        records = groups.get(name)
        return _summarize(records) if records else None

    return {
        name: _summarize(records)
        for name, records in groups.items()
    }


def bottlenecks(limit=5):
    if limit < 1:
        raise ValueError("limit must be positive")

    results = [
        {"name": name, **data}
        for name, data in stats().items()
    ]

    return sorted(
        results,
        key=lambda item: item["avg_seconds"],
        reverse=True
    )[:limit]


def reset():
    with _lock:
        _records.clear()
