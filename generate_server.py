"""Generate a small mock REST server from an OpenAPI file (YAML or JSON)."""
import argparse
from pathlib import Path

import yaml

METHODS = ("get", "post", "put", "patch", "delete")

TEMPLATE = '''"""Mock server generated from an OpenAPI file."""
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

ROUTES = __ROUTES__


class Handler(BaseHTTPRequestHandler):
    def respond(self):
        path = self.path.split("?")[0]
        for method, template, status, body in ROUTES:
            pattern = "[^/]+".join(re.escape(part) for part in re.split(r"{[^}]+}", template))
            if method == self.command and re.fullmatch(pattern, path):
                return self.send(status, body)
        self.send(404, {"error": "not found"})

    def send(self, status, body):
        data = b"" if status == 204 else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = respond


def serve(port=8000):
    return HTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    print("Listening on http://127.0.0.1:8000")
    serve().serve_forever()
'''


def routes(spec):
    """List (method, path, status, example body) for every operation."""
    found = []
    for path, item in spec["paths"].items():
        for method in METHODS:
            if method not in item:
                continue
            responses = item[method].get("responses", {})
            code = next((c for c in responses if str(c).startswith("2")), 200)
            content = (responses.get(code) or {}).get("content", {}).get("application/json", {})
            found.append((method.upper(), path, int(code), content.get("example", {})))
    return found


def generate(openapi_file, output_file="server.py"):
    spec = yaml.safe_load(Path(openapi_file).read_text(encoding="utf-8"))
    found = routes(spec)
    Path(output_file).write_text(TEMPLATE.replace("__ROUTES__", repr(found)), encoding="utf-8")
    return found


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("openapi_file")
    parser.add_argument("-o", "--output", default="server.py")
    args = parser.parse_args()
    print(f"Wrote {args.output} with {len(generate(args.openapi_file, args.output))} route(s).")
