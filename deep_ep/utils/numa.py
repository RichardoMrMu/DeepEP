import os
import warnings
from pathlib import Path
from typing import Union

NUMA_BALANCING_PATH = Path("/proc/sys/kernel/numa_balancing")
SUPPRESS_NUMA_BALANCING_WARNING_ENV = "EP_SUPPRESS_NUMA_BALANCING_WARNING"

_warned_auto_numa_balancing = False


def _env_flag_enabled(name: str) -> bool:
    return os.environ.get(name, "").lower() in ("1", "true", "yes", "on")


def is_auto_numa_balancing_enabled(
    path: Union[str, Path] = NUMA_BALANCING_PATH,
) -> bool:
    try:
        return Path(path).read_text(encoding="utf-8").strip() == "1"
    except OSError:
        return False


def warn_if_auto_numa_balancing_enabled(
    path: Union[str, Path] = NUMA_BALANCING_PATH,
    stacklevel: int = 2,
) -> None:
    global _warned_auto_numa_balancing

    if _warned_auto_numa_balancing:
        return
    if _env_flag_enabled(SUPPRESS_NUMA_BALANCING_WARNING_ENV):
        return
    if not is_auto_numa_balancing_enabled(path):
        return

    warnings.warn(
        "Linux automatic NUMA balancing is enabled. It can interrupt DeepEP "
        "internode dispatch/combine kernels with task_numa_work stalls. "
        "Consider disabling it with `sysctl kernel.numa_balancing=0` for "
        "latency-sensitive runs, or set "
        f"`{SUPPRESS_NUMA_BALANCING_WARNING_ENV}=1` to suppress this warning.",
        RuntimeWarning,
        stacklevel=stacklevel,
    )
    _warned_auto_numa_balancing = True
