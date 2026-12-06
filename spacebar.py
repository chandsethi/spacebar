#!/usr/bin/env python3
"""Run Spacebar with your workspace saved in a JSON file.

    python3 spacebar.py                      # saves to spacebar.json next to this script
    python3 spacebar.py --data ~/work.json   # saves somewhere else
    python3 spacebar.py --port 5000          # use another port

It serves index.html at http://localhost:4747 and opens it in your browser.
Every change the page makes is written to the data file, and edits to the file
(by you, Claude or a script) show up in the page within about 2 seconds. Any
browser you open that address in sees the same workspace.

Only Python 3 is needed, nothing to install. It listens on this computer only.
Stop it with Ctrl+C.
"""
import argparse
import json
import os
import sys
import tempfile
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "index.html")
MAX_BODY = 20 * 1024 * 1024
LOCK = threading.Lock()


def file_mtime(path):
    try:
        return str(os.stat(path).st_mtime_ns)
    except FileNotFoundError:
        return None


def atomic_write(path, data):
    folder = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(prefix=".spacebar-", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def make_handler(data_path, port):
    hosts = {"localhost:%d" % port, "127.0.0.1:%d" % port}
    name = os.path.basename(data_path)

    class Handler(BaseHTTPRequestHandler):
        server_version = "Spacebar"

        def log_message(self, *args):
            pass

        def send(self, code, body, ctype="application/json; charset=utf-8"):
            if isinstance(body, (dict, list)):
                body = json.dumps(body)
            if isinstance(body, str):
                body = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def host_ok(self):
            # Refuse requests that arrive under another host name, so a web page
            # cannot reach this server by pointing its own domain at 127.0.0.1.
            if self.headers.get("Host", "") in hosts:
                return True
            self.send(403, {"error": "forbidden"})
            return False

        def path_only(self):
            return self.path.split("?", 1)[0]

        def meta(self):
            return {"app": "spacebar", "name": name, "path": data_path, "mtime": file_mtime(data_path)}

        def do_GET(self):
            if not self.host_ok():
                return
            p = self.path_only()
            if p in ("/", "/index.html"):
                try:
                    with open(PAGE, "rb") as f:
                        self.send(200, f.read(), "text/html; charset=utf-8")
                except FileNotFoundError:
                    self.send(404, "index.html is missing next to spacebar.py", "text/plain; charset=utf-8")
            elif p == "/api/meta":
                with LOCK:
                    m = self.meta()
                m["exists"] = m["mtime"] is not None
                self.send(200, m)
            elif p == "/api/data":
                with LOCK:
                    m = self.meta()
                    text = None
                    if m["mtime"] is not None:
                        with open(data_path, "rb") as f:
                            text = f.read().decode("utf-8", "replace")
                m["exists"] = text is not None
                m["data"] = text
                self.send(200, m)
            else:
                self.send(404, {"error": "not found"})

        def do_PUT(self):
            if not self.host_ok():
                return
            if self.path_only() != "/api/data":
                self.send(404, {"error": "not found"})
                return
            # A custom header makes browsers block cross-site writes unless this
            # server allows them, which it never does.
            if self.headers.get("X-Spacebar") != "1":
                self.send(403, {"error": "forbidden"})
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                size = -1
            if size <= 0 or size > MAX_BODY:
                self.send(413, {"error": "bad size"})
                return
            body = self.rfile.read(size)
            try:
                if not isinstance(json.loads(body.decode("utf-8")), dict):
                    raise ValueError("not an object")
            except ValueError:
                self.send(400, {"error": "body is not a JSON object"})
                return
            base = self.headers.get("X-Base-Mtime")
            with LOCK:
                now = file_mtime(data_path)
                # Someone else (another window, Claude, an editor) changed the
                # file since this page last read it: let the page decide.
                if base is not None and now is not None and base != now:
                    self.send(409, {"error": "changed", "mtime": now})
                    return
                try:
                    atomic_write(data_path, body)
                except OSError as e:
                    self.send(500, {"error": str(e)})
                    return
                self.send(200, {"mtime": file_mtime(data_path)})

    return Handler


def already_running(port):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/meta" % port, timeout=1) as r:
            return json.loads(r.read().decode("utf-8")).get("app") == "spacebar"
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser(description="Run Spacebar with your workspace saved in a JSON file.")
    ap.add_argument("--data", default=os.path.join(HERE, "spacebar.json"), help="workspace file (default: spacebar.json next to this script)")
    ap.add_argument("--port", type=int, default=4747, help="port on this computer (default: 4747)")
    ap.add_argument("--no-open", action="store_true", help="do not open a browser")
    a = ap.parse_args()

    data_path = os.path.abspath(os.path.expanduser(a.data))
    url = "http://localhost:%d/" % a.port
    if not os.path.isdir(os.path.dirname(data_path)):
        sys.exit("The folder for %s does not exist." % data_path)

    try:
        server = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(data_path, a.port))
    except OSError:
        if already_running(a.port):
            print("Spacebar is already running at " + url)
            if not a.no_open:
                webbrowser.open(url)
            return
        sys.exit("Port %d is in use. Try: python3 spacebar.py --port %d" % (a.port, a.port + 1))

    print("Spacebar is running at " + url)
    print("Saving to " + data_path)
    print("Press Ctrl+C to stop.")
    if not a.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
