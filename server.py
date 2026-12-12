#!/usr/bin/env python3
"""ost-free-node — the smallest proof-of-life service for a free container.

GET / (or /status) answers the node's name, hostname, uptime and its own outbound address.
Every PING_SECONDS it sends one GET to WEBHOOK_URL with X-Node / X-Exit-IP headers, so the EXIT ADDRESS of the free
server is recorded on the receiver's side (webhook.site shows the source IP of every request).

No exec, no shell, no secrets here: a public URL pointing at this service exposes nothing but the node name.
Env: NODE_NAME (label), WEBHOOK_URL (receiver), PORT (the platform's port), PING_SECONDS (default 300).
"""
import json
import os
import socket
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NODE = os.environ.get('NODE_NAME', 'node')
WEBHOOK = os.environ.get('WEBHOOK_URL', '')
PORT = int(os.environ.get('PORT', '8080'))
PING = int(os.environ.get('PING_SECONDS', '300'))
START = time.time()
state = {'exit_ip': None, 'last_ping': None, 'pings': 0, 'error': None}


def external_ip():
    for url in ('https://api.ipify.org', 'https://checkip.amazonaws.com'):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                return r.read().decode().strip()
        except Exception:
            continue
    return None


def ping():
    while True:
        try:
            ip = external_ip()
            state['exit_ip'] = ip
            if WEBHOOK:
                req = urllib.request.Request(WEBHOOK, headers={'X-Node': NODE, 'X-Exit-IP': ip or '',
                                                               'User-Agent': 'ost-free-node/1.0'})
                with urllib.request.urlopen(req, timeout=20) as r:
                    r.read(200)
            state['last_ping'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
            state['pings'] += 1
            state['error'] = None
        except Exception as e:
            state['error'] = type(e).__name__
        time.sleep(PING)


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/', '/status'):
            self.send_response(404)
            self.end_headers()
            return
        body = json.dumps({'node': NODE, 'host': socket.gethostname(), 'uptime_s': int(time.time() - START),
                           **state}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


threading.Thread(target=ping, daemon=True).start()
ThreadingHTTPServer(('0.0.0.0', PORT), H).serve_forever()
