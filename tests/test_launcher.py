import json
import urllib.request

from filomaid.launcher import _shutdown, _start_server


def test_launcher_starts_local_server():
    server, thread, url = _start_server("127.0.0.1", 0)
    try:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({})
        )
        with opener.open(url + "/api/health", timeout=5) as response:
            assert json.loads(response.read())["ok"] is True
    finally:
        _shutdown(server)
        thread.join(timeout=5)
