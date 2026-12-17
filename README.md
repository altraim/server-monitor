# server-monitor

Minimal dark server resource monitor. Three lines: CPU load, RAM usage and storage usage. Storage shows only a percentage.

## Run

```sh
python3 server.py
```

Open http://127.0.0.1:8080. Use `HOST` and `PORT` environment variables to change the address.

## Reverse proxy

`nginx.conf` is an optional nginx snippet for serving the monitor behind a
reverse proxy under a path prefix. Include it in your `server` block and adjust
the path if needed. The page uses relative URLs, so it works both at the root
of the Python server and behind a path prefix.

## How it works

- `GET /api/stats` returns live metrics as JSON.
- CPU load: delta of `/proc/stat` between samples.
- RAM usage: `MemTotal` and `MemAvailable` from `/proc/meminfo`.
- Storage usage: `shutil.disk_usage("/")`.
- Page polls the API every 2 seconds; the clock updates every second. No dependencies, Python standard library only.
