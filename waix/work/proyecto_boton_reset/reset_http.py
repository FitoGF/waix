import sys
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import reset

ESTADO = {
    'STEP': [''],
    'COLMENA_JOBS': [0],
    'trabajos': [],
    'historial': [],
    'boveda': {}
}

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/reset':
            n = reset.reset_estado(ESTADO)
            cuerpo = json.dumps({'ok': True, 'liberados': n}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(cuerpo)
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    HTTPServer(('127.0.0.1', int(sys.argv[1])), Handler).serve_forever()
