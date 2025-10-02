import sys
import time
import inspect


def _timestamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _caller() -> str:
    try:
        frame = inspect.stack()[2]
        func_name = frame.function
        if func_name == "<module>":
            # Fallback to filename if not in a function
            module = inspect.getmodule(frame.frame)
            if module and module.__name__:
                return module.__name__
            return "module"
        return func_name
    except Exception:
        return "unknown"


def info(message: str) -> None:
    print(f"[{_caller()}] {_timestamp()} [INFO] {message}", file=sys.stdout, flush=True)


def warn(message: str) -> None:
    print(f"[{_caller()}] {_timestamp()} [WARN] {message}", file=sys.stdout, flush=True)


def err(message: str) -> None:
    print(f"[{_caller()}] {_timestamp()} [ERR ] {message}", file=sys.stderr, flush=True)


def hr(char: str = "-") -> None:
    print(char * 80, flush=True)

