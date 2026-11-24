#!/usr/bin/env python3
"""Host-side real-time viewer for the emulated NAC.

Serves a web page at http://127.0.0.1:8080 :
  - GET  /            -> control page (live MJPEG stream + click/move overlay)
  - GET  /stream.mjpeg -> multipart MJPEG stream fed by POST /frame (JPEG bytes)
  - POST /frame       <- guest helper uploads JPEG frames (raw body)
  - POST /input       <- browser sends {"type":"press|move|release","x":..,"y":..} (guest coords)
  - GET  /input        -> guest helper polls queued input events (JSON lines)

Run: python3 tools/viewer.py [port]
"""
import json, queue, threading, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
frames = queue.Queue(maxsize=8)      # latest JPEG bytes
input_q = queue.Queue()              # input events from browser -> guest
clients = set()                       # MJPEG stream subscribers
cv = threading.Condition()

PAGE = """<!doctype html><html><head><meta charset=utf-8><title>NAC emu</title>
<style>body{margin:0;background:#000;color:#0f0;font-family:monospace}
#wrap{position:relative;display:inline-block}
#view{display:block;image-rendering:pixelated;background:#111}
#log{position:fixed;top:4px;left:4px;font-size:11px;white-space:pre}</style></head>
<body><div id=wrap><img id=view src="/stream.mjpeg"><div id=log></div></div>
<script>
const view=document.getElementById('view'), log=document.getElementById('log');
let W=0,H=0;
view.onload=()=>{W=view.naturalWidth;H=view.naturalHeight;};
function send(e){
  const r=view.getBoundingClientRect();
  const x=Math.round((e.clientX-r.left)/r.width*W), y=Math.round((e.clientY-r.top)/r.height*H);
  const t=e.type==='mousedown'?'press':e.type==='mouseup'?'release':'move';
  fetch('/input',{method:'POST',body:JSON.stringify({type:t,x,y})});
  log.textContent+=t+' '+x+','+y+'\\n';
}
view.onmousedown=send; view.onmouseup=send; view.onmousemove=e=>{if(e.buttons)send(e)};
view.oncontextmenu=e=>e.preventDefault();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/":
            b = PAGE.encode(); self._send(200, "text/html", b)
        elif self.path == "/input":  # guest polls input events
            try:
                ev = input_q.get(timeout=25)
                b = (json.dumps(ev) + "\n").encode()
            except queue.Empty:
                b = b"{}\n"
            self._send(200, "application/x-ndjson", b, extra=[("Access-Control-Allow-Origin", "*")])
        elif self.path == "/stream.mjpeg":
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed;boundary=frame")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            with cv:
                clients.add(self)
            try:
                while True:
                    with cv:
                        if not cv.wait(timeout=25):
                            continue
                        data = frames.get_nowait() if not frames.empty() else None
                    if data is None:
                        continue
                    self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                     + str(len(data)).encode() + b"\r\n\r\n" + data + b"\r\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                with cv:
                    clients.discard(self)
        else:
            self._send(404, "text/plain", b"nope")
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n)
        if self.path == "/frame":
            try:
                while frames.qsize() > 4: frames.get_nowait()
            except queue.Empty: pass
            frames.put(body)
            with cv: cv.notify_all()
            self._send(200, "text/plain", b"ok")
        elif self.path == "/input":
            try:
                input_q.put(json.loads(body))
            except Exception:
                pass
            self._send(200, "text/plain", b"ok", extra=[("Access-Control-Allow-Origin", "*")])
        else:
            self._send(404, "text/plain", b"nope")
    def _send(self, code, ctype, body, extra=()):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in extra: self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print(f"viewer on http://127.0.0.1:{PORT}  (open in Safari; guest uploads frames to POST /frame, polls GET /input)", flush=True)
    srv.serve_forever()
