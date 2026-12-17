import json
from pathlib import Path
from dataclasses import asdict

from .timer import now
from .metrics import _snapshot, _summarize, MAX_RECORDS


def _build_report(include_records=False):
    records = _snapshot()
    groups = {}

    for record in records:
        groups.setdefault(record.name, []).append(record)

    operations = {
        name: _summarize(items)
        for name, items in groups.items()
    }

    total = len(records)
    success = sum(r.status == "SUCCESS" for r in records)
    failed = sum(r.status == "FAILED" for r in records)
    cancelled = sum(r.status == "CANCELLED" for r in records)

    slowest = sorted(
        [
            {"name": name, **data}
            for name, data in operations.items()
        ],
        key=lambda item: item["avg_seconds"],
        reverse=True
    )[:5]

    data = {
        "generated_at": now().isoformat(),
        "retention_limit": MAX_RECORDS,
        "summary": {
            "total": total,
            "success": success,
            "failed": failed,
            "cancelled": cancelled,
            "success_rate": success / total * 100 if total else 0
        },
        "operations": operations,
        "bottlenecks": slowest
    }

    if include_records:
        data["records"] = [asdict(r) for r in records]

    return data


def report():
    data = _build_report()
    summary = data["summary"]

    print("\n========== SaStamp Report ==========")
    print(f"Generated at     : {data['generated_at']}")
    print(f"Total executions : {summary['total']}")
    print(f"Successful       : {summary['success']}")
    print(f"Failed           : {summary['failed']}")
    print(f"Cancelled        : {summary['cancelled']}")
    print(f"Success rate     : {summary['success_rate']:.2f}%")

    print("\n--- Operation Statistics ---")

    for name, stats in data["operations"].items():
        print(
            f"{name} | Calls: {stats['count']} | "
            f"Avg: {stats['avg_seconds']:.3f}s | "
            f"P95: {stats['p95_seconds']:.3f}s"
        )

    print("\n--- Bottlenecks ---")

    for index, item in enumerate(data["bottlenecks"], 1):
        print(
            f"{index}. {item['name']} | "
            f"{item['avg_seconds']:.3f}s"
        )

    print("====================================")

    return data


def export_json(path="performance.json", *, include_records=False):
    data = _build_report(include_records)

    destination = Path(path)

    with destination.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return destination
