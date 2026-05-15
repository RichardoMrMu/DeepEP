import importlib.util
import warnings
from pathlib import Path


def _load_numa_module():
    module_path = Path(__file__).parents[2] / "deep_ep" / "utils" / "numa.py"
    spec = importlib.util.spec_from_file_location("deep_ep_utils_numa", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_warn_if_auto_numa_balancing_enabled(tmp_path, monkeypatch):
    numa = _load_numa_module()
    numa_balancing = tmp_path / "numa_balancing"
    numa_balancing.write_text("1\n", encoding="utf-8")

    monkeypatch.delenv(numa.SUPPRESS_NUMA_BALANCING_WARNING_ENV, raising=False)

    with warnings.catch_warnings(record=True) as records:
        warnings.simplefilter("always")
        numa.warn_if_auto_numa_balancing_enabled(path=numa_balancing)

    assert len(records) == 1
    assert "automatic NUMA balancing is enabled" in str(records[0].message)


def test_warn_if_auto_numa_balancing_enabled_suppressed(tmp_path, monkeypatch):
    numa = _load_numa_module()
    numa_balancing = tmp_path / "numa_balancing"
    numa_balancing.write_text("1\n", encoding="utf-8")

    monkeypatch.setenv(numa.SUPPRESS_NUMA_BALANCING_WARNING_ENV, "1")

    with warnings.catch_warnings(record=True) as records:
        warnings.simplefilter("always")
        numa.warn_if_auto_numa_balancing_enabled(path=numa_balancing)

    assert records == []


def test_is_auto_numa_balancing_enabled_false_for_zero(tmp_path):
    numa = _load_numa_module()
    numa_balancing = tmp_path / "numa_balancing"
    numa_balancing.write_text("0\n", encoding="utf-8")

    assert not numa.is_auto_numa_balancing_enabled(numa_balancing)
