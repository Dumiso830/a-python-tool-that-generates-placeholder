import pytest
from openapi_python_parser import openapi

def test_openapi_parser():
    openapi_file = 'examples/openapi.yaml'
    openapi_data = openapi.openapi_file(openapi_file)
    assert isinstance(openapi_data, dict)
    assert 'paths' in openapi_data