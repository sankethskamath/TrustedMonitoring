"""Run the repository suite with external Python networking disabled."""
import os
from pathlib import Path
import sys


def offline(event, args):
    if event in {"socket.connect", "socket.bind", "socket.sendto", "socket.getaddrinfo"}:
        raise RuntimeError("Network disabled for offline verification")


if __name__ == "__main__":
    sys.addaudithook(offline)
    os.environ.update(HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1",
                      PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg")
    os.chdir(Path(__file__).resolve().parent)
    import pytest
    raise SystemExit(pytest.main(["-q", "--tb=short"]))
