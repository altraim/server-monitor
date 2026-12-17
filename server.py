#!/usr/bin/env python3
"""Minimal server resource monitor.

Serves a static page and a small JSON API with live metrics:
CPU load, RAM usage and storage usage.
"""

import json
import os
import shutil
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(ROOT, "static")
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8080"))

_prev_cpu = None
_cache = {"ts": 0.0, "payload": None}


def read_cpu_times():
    with open("/proc/stat", "r", encoding="ascii") as fh:
        fields = fh.readline().split()
    values = [int(v) for v in fields[1:]]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    total = sum(values)
    return total, idle


def cpu_percent():
    """CPU load since the previous sample (non-blocking on first call)."""
    global _prev_cpu
    total, idle = read_cpu_times()
    if _prev_cpu is None:
        _prev_cpu = (total, idle)
        time.sleep(0.15)
        total, idle = read_cpu_times()
    d_total = total - _prev_cpu[0]
    d_idle = idle - _prev_cpu[1]
    _prev_cpu = (total, idle)
    if d_total <= 0:
        return 0.0
    return max(0.0, min(100.0, 100.0 * (d_total - d_idle) / d_total))


def ram_percent():
    mem = {}
    with open("/proc/meminfo", "r", encoding="ascii") as fh:
        for line in fh:
            key, _, rest = line.partition(":")
            mem[key] = int(rest.strip().split()[0])
    total = mem.get("MemTotal", 0)
    available = mem.get("MemAvailable", mem.get("MemFree", 0))
    if total <= 0:
        return 0.0
    used = total - available
    return max(0.0, min(100.0, 100.0 * used / total))


def storage_percent():
    usage = shutil.disk_usage("/")
    if usage.total <= 0:
        return 0.0
    return max(0.0, min(100.0, 100.0 * usage.used / usage.total))


def metrics():
    now = time.monotonic()
    if _cache["payload"] is not None and now - _cache["ts"] < 0.5:
        return _cache["payload"]
    payload = {
        "cpu": round(cpu_percent(), 1),
        "ram": round(ram_percent(), 1),
        "storage": round(storage_percent(), 1),
        "host": os.uname().nodename,
        "time": int(time.time()),
    }
    _cache.update(ts=now, payload=payload)
    return payload


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC, **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] in ("/api/stats", "/api/stats/"):
            body = json.dumps(metrics()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, fmt, *args):
        pass


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"server-monitor: http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
