import psutil
import os

_pid = os.getpid()
_process = psutil.Process(_pid)

def get_real_memory() -> int:
    total = _process.memory_full_info().uss
    for child in _process.children(recursive=True):
        try:
            total += child.memory_full_info().uss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return total
