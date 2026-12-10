"""Compila todas as cartas do manifesto num único targets.mind (MindAR, no Chrome headless)."""
import base64, http.server, json, subprocess, threading
from pathlib import Path

SCRATCH = Path(__file__).parent
PROJ = Path(r"C:\Feerica\claude\ScapeRoom")
manifesto = json.loads((SCRATCH / "manifesto.json").read_text(encoding="utf-8"))
imagens = [f"/fotos/{m['ficheiro']}" for m in manifesto]

PAGINA = f"""<!DOCTYPE html><html><body><script type="module">
import * as M from "https://cdn.jsdelivr.net/npm/mind-ar@1.2.5/dist/mindar-image.prod.js";
const enviar = (t) => fetch('/r', {{method: 'POST', body: t}});
try {{
  const imgs = await Promise.all({json.dumps(imagens)}.map(async (src) => {{
    const img = new Image(); img.src = src; await img.decode(); return img; }}));
  const compiler = new M.Compiler();
  let ultimo = -10;
  await compiler.compileImageTargets(imgs, (p) => {{ if (p - ultimo >= 10) {{ ultimo = p; enviar('PROGRESSO:' + Math.round(p)); }} }});
  const buf = new Uint8Array(await compiler.exportData());
  let s = ''; for (let i = 0; i < buf.length; i++) s += String.fromCharCode(buf[i]);
  await enviar('MIND:' + btoa(s));
}} catch (e) {{ await enviar('ERRO:' + e); }}
</script></body></html>"""

fim = threading.Event()

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(PROJ), **k)
    def do_GET(self):
        if self.path == "/compilar.html":
            corpo = PAGINA.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
            self.wfile.write(corpo)
        else:
            super().do_GET()
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        self.send_response(200); self.end_headers()
        if body.startswith("MIND:"):
            dados = base64.b64decode(body[5:])
            (PROJ / "targets.mind").write_bytes(dados)
            print(f"GUARDADO targets.mind ({len(dados)} bytes, {len(imagens)} alvos)", flush=True); fim.set()
        else:
            print(body[:300], flush=True)
            if body.startswith("ERRO:"):
                fim.set()
    def log_message(self, *a):
        pass

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
chrome = subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new",
    f"--user-data-dir={SCRATCH / 'chrome-prof'}", "--enable-unsafe-swiftshader", "--remote-debugging-port=0",
    "http://127.0.0.1:8765/compilar.html"])
try:
    if not fim.wait(540):
        print("TEMPO ESGOTADO")
finally:
    chrome.kill(); srv.shutdown()
