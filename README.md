# SaStamp

### Synchronous & Asynchronous Stamp

**Every execution. Every millisecond.**

SaStamp is a lightweight, zero-dependency Python library
for execution timing, latency tracking, concurrent task
measurement, performance statistics, and reporting.

## Features

- Precise execution timing and timestamps
- Automatic synchronous and asynchronous function tracking
- Concurrent task timing
- API and database latency tracking
- Performance statistics and bottleneck detection
- Automated reports and JSON export

## Installation

Requires Python 3.10 or later.

Install from GitHub:

    pip install git+https://github.com/sashank33v/sastamp.git

Install from PyPI:

    pip install sastamp

## Quick Start

### Basic Execution Timing

    import time
    import sastamp as sa

    stamp = sa.start()
    time.sleep(2)
    sa.execute(stamp)

### Automatic Function Tracking

    import time
    import sastamp as sa

    @sa.measure
    def fetch_data():
        time.sleep(1)
        return "Data received"

    fetch_data()

### Asynchronous Function Tracking

    import asyncio
    import sastamp as sa

    @sa.measure
    async def fetch_data():
        await asyncio.sleep(1)

    asyncio.run(fetch_data())

### Concurrent Task Timing

    import asyncio
    import sastamp as sa

    async def task(seconds):
        await asyncio.sleep(seconds)
        return seconds

    async def main():
        results = await sa.gather(
            task(1),
            task(2),
            task(3)
        )
        print(results)

    asyncio.run(main())

### Operation Latency Tracking

    import time
    import sastamp as sa

    with sa.track("Database query"):
        time.sleep(1)

### Performance Analysis

    sa.stats()
    sa.bottlenecks()
    sa.report()
    sa.export_json("performance.json")

## Public API

| Method | Description |
|--------|-------------|
| now() | Current timezone-aware timestamp |
| start() | Capture starting timestamp |
| since(stamp) | Calculate elapsed seconds |
| execute(stamp) | Display execution details |
| measure | Automatic function timing decorator |
| gather() | Concurrent task execution tracking |
| track(name) | Sync and async context manager |
| stats(name=None) | Execution statistics |
| bottlenecks(limit=5) | Slowest recorded operations |
| reset() | Clear collected metrics |
| report() | Generate performance report |
| export_json() | Export report as JSON |

## Design Principles

- Zero external runtime dependencies
- Monotonic performance timing
- Synchronous and asynchronous support
- Thread-safe metrics storage
- Original exception propagation
- Bounded metrics retention

## Limitations

- Metrics are stored in process memory.
- Only the latest 10,000 records are retained.
- Metrics are lost when the process restarts.
- Manual timers do not automatically populate statistics.
- Operations with identical names are grouped together.
- Nested instrumentation may record multiple observations.
- JSON export overwrites existing destination files.
- API tracking measures elapsed time, not HTTP status codes.

## Development

    git clone https://github.com/sashank33v/sastamp.git
    cd sastamp
    python -m venv .venv
    source .venv/bin/activate
    pip install -e .
    python -m unittest discover -s tests -v

## Contributing

Bug reports, suggestions, and pull requests are welcome.

## Author

V Sai Sashank

## License

MIT License. See LICENSE for details.
