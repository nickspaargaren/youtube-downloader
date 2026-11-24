import html
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote

PAGE = """<!doctype html>
<html lang=en>
<meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>yt-dlp</title>
<style>
:root {
  color-scheme: dark;
  --room: #0d0c0a;
  --reel: #161410;
  --reel-raised: #1e1b16;
  --gate: #090806;
  --line: rgba(255, 240, 214, 0.08);
  --line-strong: rgba(255, 240, 214, 0.16);
  --leader: #f1e9d8;
  --leader-2: #b8ad98;
  --leader-3: #7f7666;
  --beam: #e9a23b;
  --beam-ink: #1a1206;
  --phosphor: #9cc98a;
  --ember: #e0705a;
  --radius-sm: 6px;
  --radius-lg: 12px;
  font-family: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html { -webkit-font-smoothing: antialiased; }
body {
  margin: 0;
  min-height: 100vh;
  background: var(--room);
  color: var(--leader);
  font-size: 14px;
  line-height: 1.5;
}
main { max-width: 760px; margin: 0 auto; padding: 56px 24px 96px; }
.eyebrow {
  margin: 0 0 8px;
  font: 500 11px/1 ui-monospace, SFMono-Regular, Menlo, monospace;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--leader-3);
}
h1 { margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -0.02em; text-wrap: balance; }
h2 { margin: 0; font-size: 16px; font-weight: 600; letter-spacing: -0.01em; }
.panel {
  margin-top: 28px;
  padding: 20px;
  background: var(--reel);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
}
.field-label { display: block; margin-bottom: 8px; font-size: 12px; font-weight: 500; color: var(--leader-2); }
input[type=url] {
  width: 100%;
  height: 44px;
  padding: 0 14px;
  background: var(--gate);
  color: var(--leader);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-sm);
  font: inherit;
  transition: border-color 150ms ease, box-shadow 150ms ease;
}
input[type=url]::placeholder { color: var(--leader-3); }
input[type=url]:focus { outline: none; border-color: var(--beam); box-shadow: 0 0 0 3px rgba(233, 162, 59, 0.18); }
.controls { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.format { display: inline-flex; padding: 3px; gap: 2px; background: var(--gate); border: 1px solid var(--line); border-radius: 8px; }
.format label { position: relative; }
.format input { position: absolute; opacity: 0; pointer-events: none; }
.format span {
  display: block;
  padding: 6px 12px;
  border-radius: 6px;
  color: var(--leader-2);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 150ms ease, color 150ms ease;
}
.format span:hover { color: var(--leader); }
.format input:checked + span { background: var(--reel-raised); color: var(--leader); box-shadow: inset 0 0 0 1px var(--line-strong); }
.format input:focus-visible + span { outline: 2px solid var(--beam); outline-offset: 2px; }
button {
  font: inherit;
  cursor: pointer;
  transition: background 150ms ease, color 150ms ease, transform 120ms ease, border-color 150ms ease;
}
button:active { transform: scale(0.97); }
button:focus-visible { outline: 2px solid var(--beam); outline-offset: 2px; }
.primary {
  height: 40px;
  padding: 0 18px;
  background: var(--beam);
  color: var(--beam-ink);
  border: 0;
  border-radius: var(--radius-sm);
  font-weight: 600;
}
.primary:hover { background: #f0b04f; }
.primary:disabled { opacity: 0.5; cursor: progress; transform: none; }
.beam { margin-top: 18px; }
.beam-track { position: relative; height: 4px; background: var(--gate); border-radius: 2px; overflow: hidden; }
.beam-fill {
  height: 100%;
  width: 0;
  background: linear-gradient(90deg, rgba(233, 162, 59, 0.4), var(--beam));
  box-shadow: 0 0 12px rgba(233, 162, 59, 0.6);
  border-radius: 2px;
  transition: width 300ms cubic-bezier(0.23, 1, 0.32, 1);
}
.beam-readout {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font: 500 12px/1 ui-monospace, SFMono-Regular, Menlo, monospace;
  color: var(--leader-3);
  font-variant-numeric: tabular-nums;
}
#status { min-height: 20px; margin: 16px 0 0; font-size: 13px; color: var(--leader-2); }
#status:empty { display: none; }
.library { margin-top: 48px; }
.library-head { display: flex; align-items: baseline; justify-content: space-between; padding-bottom: 12px; border-bottom: 1px solid var(--line); }
.count { font: 500 12px/1 ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--leader-3); font-variant-numeric: tabular-nums; }
#files ul { list-style: none; margin: 0; padding: 0; }
#files li {
  display: grid;
  grid-template-columns: 112px minmax(0, 1fr) auto;
  align-items: center;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid var(--line);
}
.thumb {
  width: 112px;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  border-radius: var(--radius-sm);
  background: var(--reel-raised);
  box-shadow: inset 0 0 0 1px var(--line);
}
.thumb-empty {
  width: 112px;
  aspect-ratio: 16 / 9;
  border-radius: var(--radius-sm);
  background: var(--reel-raised);
  box-shadow: inset 0 0 0 1px var(--line);
}
.name {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--leader);
  text-decoration: none;
  font-size: 14px;
}
.name:hover { color: var(--beam); }
.delete {
  height: 30px;
  padding: 0 10px;
  background: transparent;
  color: var(--leader-3);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  font-size: 13px;
}
.delete:hover { color: var(--ember); border-color: rgba(224, 112, 90, 0.3); background: rgba(224, 112, 90, 0.08); }
.empty { margin: 0; padding: 40px 0; text-align: center; color: var(--leader-3); }
footer { margin-top: 48px; font-size: 12px; color: var(--leader-3); }
@media (max-width: 560px) {
  main { padding: 32px 16px 72px; }
  #files li { grid-template-columns: 88px minmax(0, 1fr); }
  .thumb, .thumb-empty { width: 88px; }
  .delete { grid-column: 2; justify-self: start; padding-left: 0; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; }
}
</style>
<main>
<header>
<p class=eyebrow>Version {version}</p>
<h1>Download a video</h1>
</header>
<section class=panel>
<form>
<label class=field-label for=url>Video link</label>
<input id=url name=url type=url placeholder="https://www.youtube.com/watch?v=..." required>
<div class=controls>
<div class=format role=radiogroup>
<label><input type=radio name=format value=video checked><span>Video (mp4)</span></label>
<label><input type=radio name=format value=audio><span>Audio (mp3)</span></label>
</div>
<button class=primary>Download</button>
</div>
</form>
<div class=beam id=beam hidden>
<div class=beam-track><div class=beam-fill id=bar></div></div>
<div class=beam-readout><span>Transferring</span><span id=pct>0%</span></div>
</div>
<p id=status role=status></p>
</section>
<section class=library>
<div class=library-head><h2>Library</h2><span class=count id=count>{count}</span></div>
<div id=files>{files}</div>
</section>
</main>
<script>
const form = document.querySelector("form"), beam = document.getElementById("beam"), bar = document.getElementById("bar"), pct = document.getElementById("pct"), status = document.getElementById("status"), submit = form.querySelector("button");
const setPct = value => { bar.style.width = value + "%"; pct.textContent = Math.round(value) + "%"; };
form.onsubmit = async e => {
  e.preventDefault();
  beam.hidden = false; setPct(0); status.textContent = "Downloading..."; submit.disabled = true;
  let text = "";
  try {
    const res = await fetch("/download", {method: "POST", body: new URLSearchParams(new FormData(form))});
    if (res.status === 400) {
      beam.hidden = true;
      submit.disabled = false;
      status.textContent = "Please enter a valid URL starting with http.";
      return;
    }
    const reader = res.body.getReader(), decoder = new TextDecoder();
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      text += decoder.decode(value, {stream: true});
      const pct = [...text.matchAll(/(\\d+(?:\\.\\d+)?)%/g)].pop();
      if (pct) setPct(parseFloat(pct[1]));
    }
  } catch (err) {
    beam.hidden = true;
    submit.disabled = false;
    status.textContent = "Could not reach the server. Try again.";
    return;
  }
  submit.disabled = false;
  const errors = text.split("\\n").filter(line => line.startsWith("ERROR:"));
  const exit = (text.match(/EXIT:(\\d+)/) || [])[1];
  if (exit === "0") status.textContent = "Done.";
  else if (errors.length) status.textContent = errors[errors.length - 1];
  else status.textContent = `Download failed (exit code ${exit ?? "unknown"}). Check the server logs for details.`;
  const doc = new DOMParser().parseFromString(await (await fetch("/")).text(), "text/html");
  document.getElementById("files").innerHTML = doc.getElementById("files").innerHTML;
  document.getElementById("count").textContent = doc.getElementById("count").textContent;
};
document.getElementById("files").onclick = async e => {
  const name = e.target.dataset.name;
  if (!name || !confirm(`Delete ${name}?`)) return;
  await fetch("/delete", {method: "POST", body: new URLSearchParams({name})});
  e.target.parentElement.remove();
  const count = document.getElementById("count"), n = document.querySelectorAll("#files li").length;
  count.textContent = `${n} item${n === 1 ? "" : "s"}`;
};
</script>"""


def files():
    names = sorted(name for name in os.listdir("/downloads") if name.endswith((".mp4", ".mp3")))
    if not names:
        return '<p class=empty>Nothing here yet. Paste a link above to start.</p>'
    items = []
    for name in names:
        thumb = name[:-4] + ".jpg"
        img = f'<img class=thumb src="/files/{quote(thumb)}" alt="" loading=lazy>' if os.path.isfile(os.path.join("/downloads", thumb)) else '<span class=thumb-empty></span>'
        items.append(f'<li>{img}<a class=name href="/files/{quote(name)}">{html.escape(name)}</a> <button class=delete data-name="{html.escape(name)}">Delete</button></li>')
    return "<ul>" + "".join(items) + "</ul>"


def count():
    n = sum(1 for name in os.listdir("/downloads") if name.endswith((".mp4", ".mp3")))
    return f"{n} item{'' if n == 1 else 's'}"


def prune_archive():
    path = "/downloads/archive.txt"
    if not os.path.isfile(path):
        return
    names = os.listdir("/downloads")
    with open(path) as f:
        lines = f.readlines()
    keep = [line for line in lines if not (len(line.split()) == 2 and not any(f"[{line.split()[1]}]." in n for n in names))]
    if len(keep) != len(lines):
        with open(path, "w") as f:
            f.writelines(keep)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/files/"):
            return self.serve_file(unquote(self.path[len("/files/"):]))
        page = PAGE.replace("{files}", files()).replace("{count}", count()).replace("{version}", os.environ.get("APP_VERSION", "dev")).encode()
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
        prune_archive()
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
