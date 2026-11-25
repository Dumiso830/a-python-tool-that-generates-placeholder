import os
import json
import yaml
import argparse
import http.server
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
from pathlib import Path
from typing import Dict

class OpenAPIToServer:
    def __init__(self, openapi_file: str, output_file: str):
        self.openapi_file = openapi_file
        self.output_file = output_file
        self.server = None
        self.routes = []

    def generate(self):
        with open(self.openapi_file, 'r') as f:
            self.openapi = yaml.safe_load(f)

        # Parse OpenAPI YAML
        for path in self.openapi['paths']:
            for method in ['GET', 'POST', 'PUT', 'DELETE']:
                route = {'method': method, 'path': path}
                self.routes.append(route)

        # Generate the REST API server
        class RequestHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                for route in self.routes:
                    if route['method'] == 'GET' and urlparse(self.path).path == route['path']:
                        self.send_response(200)
                        self.send_header('Content-Type', 'text/plain')
                        self.end_headers()
                        self.wfile.write(route['path'].encode())
                        return
            self.send_response(404)
            self.end_headers()
        
        server_address = ('', 8000)
        httpd = HTTPServer(server_address, RequestHandler)
        self.server = httpd
        print(f'Server generated successfully.
')

    def run(self):
        self.generate()
        server_port = 8000
        server_address = ('', server_port)
        httpd = HTTPServer(server_address, RequestHandler)
        httpd.serve_forever()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='OpenAPI to REST API Server Generator')
    parser.add_argument('openapi_file', help='Path to OpenAPI YAML file')
    parser.add_argument('-o', '--output', help='Output file name', default='server.py')
    args = parser.parse_args()
    openapi_file = args.openapi_file
    output_file = args.output
    server = OpenAPIToServer(openapi_file, output_file)
    server.run()
