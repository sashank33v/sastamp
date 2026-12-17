import asyncio
from functools import wraps
from inspect import iscoroutinefunction

from .timer import start, since


def measure(func):

    if iscoroutinefunction(func):

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            stamp = start()
            status = "SUCCESS"

            try:
                return await func(*args, **kwargs)

            except asyncio.CancelledError:
                status = "CANCELLED"
                raise

            except BaseException:
                status = "FAILED"
                raise

            finally:
                print(
                    f"{func.__name__} | ASYNC | "
                    f"{since(stamp):.3f}s | {status}"
                )

        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        stamp = start()
        status = "SUCCESS"

        try:
            return func(*args, **kwargs)

        except BaseException:
            status = "FAILED"
            raise

        finally:
            print(
                f"{func.__name__} | SYNC | "
                f"{since(stamp):.3f}s | {status}"
            )

    return sync_wrapper
