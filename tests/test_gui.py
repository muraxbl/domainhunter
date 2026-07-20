import queue
from unittest.mock import MagicMock

import pytest

pytest.importorskip("tkinter")

from domainhunter.gui import DomainHunterApp


def test_worker_passes_saved_whois_path_to_hunter():
    app = DomainHunterApp.__new__(DomainHunterApp)
    app.events = queue.Queue()
    app.hunter_factory = MagicMock()
    app.hunter_factory.return_value.iter_results.return_value = []

    app._run_checks(["example"], ["io"], "C:/Tools/whois.exe")

    app.hunter_factory.assert_called_once_with("C:/Tools/whois.exe")
    assert app.events.get_nowait() == ("done", None)
