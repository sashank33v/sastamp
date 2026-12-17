from dataclasses import dataclass
from datetime import datetime
from time import perf_counter


@dataclass(frozen=True)
class Stamp:
    timestamp: datetime
    counter: float


def now() -> datetime:
    return datetime.now().astimezone()


def start() -> Stamp:
    return Stamp(
        timestamp=now(),
        counter=perf_counter()
    )


def since(stamp: Stamp) -> float:
    return perf_counter() - stamp.counter


def execute(stamp: Stamp) -> float:
    elapsed = since(stamp)
    completed_at = now()

    print(f"Started at     : {stamp.timestamp:%H:%M:%S.%f}")
    print(f"Completed at   : {completed_at:%H:%M:%S.%f}")
    print(f"Execution time : {elapsed:.3f}s")

    return elapsed
