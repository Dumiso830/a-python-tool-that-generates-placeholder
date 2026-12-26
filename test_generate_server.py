import json
import runpy
import threading
import urllib.error
import urllib.request

import pytest

from generate_server import generate


def test_generated_server_answers(tmp_path):
    out = tmp_path / "server.py"
    assert len(generate("examples/openapi.yaml", out)) == 3
    server = runpy.run_path(str(out))["serve"](0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(base + "/pets") as reply:
            assert json.load(reply) == [{"id": 1, "name": "Rex"}]
        request = urllib.request.Request(base + "/pets/7", method="DELETE")
        with urllib.request.urlopen(request) as reply:
            assert reply.status == 204
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(base + "/unknown")
    finally:
        server.shutdown()
        server.server_close()
