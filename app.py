import html
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote

PAGE = """<!doctype html><title>yt-dlp</title><small>Version {version}</small>
<h1>Download a video</h1>
<form><input name=url type=url placeholder="https://www.youtube.com/watch?v=..." size=60 required> <select name=format><option value=video>Video (mp4)</option><option value=audio>Audio (mp3)</option></select> <button>Download</button></form>
<progress id=bar max=100 value=0 hidden></progress> <p id=status></p>
<h2>Downloads</h2><div id=files>{files}</div>
<script>
const form = document.querySelector("form"), bar = document.getElementById("bar"), status = document.getElementById("status");
form.onsubmit = async e => {
  e.preventDefault();
  bar.hidden = false; bar.value = 0; status.textContent = "Downloading...";
  let text = "";
  try {
    const res = await fetch("/download", {method: "POST", body: new URLSearchParams(new FormData(form))});
    if (res.status === 400) {
      bar.hidden = true;
      status.textContent = "Please enter a valid URL starting with http.";
      return;
    }
    const reader = res.body.getReader(), decoder = new TextDecoder();
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      text += decoder.decode(value, {stream: true});
      const pct = [...text.matchAll(/(\\d+(?:\\.\\d+)?)%/g)].pop();
      if (pct) bar.value = parseFloat(pct[1]);
    }
  } catch (err) {
    bar.hidden = true;
    status.textContent = "Could not reach the server. Try again.";
    return;
  }
  const errors = text.split("\\n").filter(line => line.startsWith("ERROR:"));
  const exit = (text.match(/EXIT:(\\d+)/) || [])[1];
  if (exit === "0") status.textContent = "Done.";
  else if (errors.length) status.textContent = errors[errors.length - 1];
  else status.textContent = `Download failed (exit code ${exit ?? "unknown"}). Check the server logs for details.`;
  const doc = new DOMParser().parseFromString(await (await fetch("/")).text(), "text/html");
  document.getElementById("files").innerHTML = doc.getElementById("files").innerHTML;
};
document.getElementById("files").onclick = async e => {
  const name = e.target.dataset.name;
  if (!name || !confirm(`Delete ${name}?`)) return;
  await fetch("/delete", {method: "POST", body: new URLSearchParams({name})});
  e.target.parentElement.remove();
};
</script>"""


def files():
    names = sorted(name for name in os.listdir("/downloads") if name.endswith((".mp4", ".mp3")))
    items = []
    for name in names:
        thumb = name[:-4] + ".jpg"
        img = f'<img src="/files/{quote(thumb)}" width=160> ' if os.path.isfile(os.path.join("/downloads", thumb)) else ""
        items.append(f'<li>{img}<a href="/files/{quote(name)}">{html.escape(name)}</a> <button data-name="{html.escape(name)}">Delete</button></li>')
    return "<ul>" + "".join(items) + "</ul>"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/files/"):
            return self.serve_file(unquote(self.path[len("/files/"):]))
        page = PAGE.replace("{files}", files()).replace("{version}", os.environ.get("APP_VERSION", "dev")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def serve_file(self, name):
        path = os.path.join("/downloads", os.path.basename(name))
        if not os.path.isfile(path):
            return self.send_error(404)
        size = os.path.getsize(path)
        start, end, code = 0, size - 1, 200
        if rng := self.headers.get("Range"):
            first, last = rng.removeprefix("bytes=").split("-")
            start = int(first) if first else size - int(last)
            end = min(int(last) if first and last else size - 1, size - 1)
            code = 206
        length = end - start + 1
        self.send_response(code)
        types = {".jpg": "image/jpeg", ".mp3": "audio/mpeg"}
        self.send_header("Content-Type", types.get(name[-4:], "video/mp4"))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            while length > 0:
                chunk = f.read(min(1 << 20, length))
                self.wfile.write(chunk)
                length -= len(chunk)

    def do_POST(self):
        params = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        if self.path == "/delete":
            name = os.path.basename(params.get("name", [""])[0])
            if name.endswith((".mp4", ".mp3")):
                for file in (name, name[:-4] + ".jpg"):
                    if os.path.isfile(os.path.join("/downloads", file)):
                        os.remove(os.path.join("/downloads", file))
            self.send_response(200)
            self.end_headers()
            return
        url = params.get("url", [""])[0].strip()
        if not url.startswith("http"):
            return self.send_error(400, "Invalid URL")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Connection", "close")
        self.end_headers()
        if params.get("format", ["video"])[0] == "audio":
            fmt = ["-x", "--audio-format", "mp3"]
        else:
            fmt = ["--merge-output-format", "mp4", "-S", "vcodec:h264,ext:mp4:m4a"]
        p = subprocess.Popen(
            ["yt-dlp", "--no-playlist", "--newline", "--remote-components", "ejs:github",
             *fmt,
             "--write-thumbnail", "--convert-thumbnails", "jpg",
             "--sponsorblock-mark", "all",
             "--download-archive", "/downloads/archive.txt",
             "-P", "/downloads", "-o", "%(title)s [%(id)s].%(ext)s", url],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
        )
        for line in p.stdout:
            try:
                self.wfile.write(line.encode())
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
        code = p.wait()
        try:
            self.wfile.write(f"\nEXIT:{code}\n".encode())
        except (BrokenPipeError, ConnectionResetError):
            pass


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
