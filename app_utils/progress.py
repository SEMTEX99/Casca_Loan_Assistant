from contextlib import contextmanager
from tqdm import tqdm


def progress(iterable, desc: str = "", total: int = None, unit: str = "it", leave: bool = False):
    return tqdm(iterable, desc=desc, total=total, unit=unit, leave=leave)


@contextmanager
def progress_task(total: int, desc: str = "", unit: str = "it", leave: bool = False):
    pbar = tqdm(total=total, desc=desc, unit=unit, leave=leave)
    try:
        yield pbar
    finally:
        pbar.close()

