import pytest
from openapi_to_server import OpenAPIToServer

def test_generate_server():
    openapi_file = 'examples/openapi.yaml'
    output_file = 'examples/server.py'
    server = OpenAPIToServer(openapi_file, output_file)
    assert server.server is not None
    assert server.routes