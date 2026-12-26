# OpenAPI mock server generator

Reads an OpenAPI file (YAML or JSON) and writes a small standalone server that answers every path with the example
response from the file. It is a mock for development, not a production server: it does not validate requests.

```sh
pip install -r requirements.txt
python generate_server.py examples/openapi.yaml -o server.py
python server.py
```

## Test

```sh
pip install -r requirements.txt pytest
pytest -q
```
