"""Para cada carta: câmara falsa a mostrá-la (rodada e reduzida), regista que carta(s) o jogo reconhece e quanto demora."""
import functools, http.server, io, json, subprocess, sys, threading, time, urllib.request
from pathlib import Path
from PIL import Image

SCRATCH = Path(__file__).parent
sys.path.insert(0, str(SCRATCH / "pylib"))
import websocket

PROJ = Path(r"C:\Feerica\claude\ScapeRoom")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
manifesto = json.loads((SCRATCH / "manifesto.json").read_text(encoding="utf-8"))
so = [int(a) for a in sys.argv[1:]]  # opcional: só alguns índices

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(PROJ))
handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8766), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

def video(ficheiro, angulo):
    carta = Image.open(PROJ / "fotos" / ficheiro).convert("RGB")
    carta = carta.resize((270, 377)).rotate(angulo, expand=True, fillcolor=(90, 90, 90))
    frame = Image.new("RGB", (640, 480), (90, 90, 90))
    frame.paste(carta, ((640 - carta.width) // 2, (480 - carta.height) // 2))
    buf = io.BytesIO(); frame.save(buf, "JPEG", quality=88)
    destino = SCRATCH / "camara.mjpeg"
    destino.write_bytes(buf.getvalue() * 80)
    return destino

def testar(i, carta, angulo):
    cam = video(carta["ficheiro"], angulo)
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={SCRATCH / 'chrome-prof'}",
        "--remote-debugging-port=9333", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
        f"--use-file-for-fake-video-capture={cam}", "--enable-unsafe-swiftshader", "--window-size=480,900", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9333/json")); break
            except Exception:
                time.sleep(0.5)
        ws = websocket.create_connection(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"])
        n = [0]
        def js(expr):
            n[0] += 1
            ws.send(json.dumps({"id": n[0], "method": "Runtime.evaluate", "params": {"expression": expr, "awaitPromise": True, "returnByValue": True}}))
            while True:
                m = json.loads(ws.recv())
                if m.get("id") == n[0]:
                    return m.get("result", {}).get("result", {}).get("value")
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": "Page.navigate", "params": {"url": "http://127.0.0.1:8766/index.html"}}))
        for _ in range(60):
            time.sleep(0.5)
            if js("!!(document.getElementById('cena') && document.getElementById('cena').hasLoaded)"):
                break
        js("localStorage.clear(); document.getElementById('btn-comecar').click(); 1")
        t0 = time.time(); vistas = []; primeiro = None
        while time.time() - t0 < 25:
            time.sleep(0.4)
            if not js("document.getElementById('inicio').hidden"):
                t0 = time.time() if primeiro is None and time.time() - t0 < 1 else t0
            titulo = js("document.getElementById('pista').hidden ? null : document.getElementById('pista-titulo').textContent")
            if titulo:
                if primeiro is None:
                    primeiro = time.time() - t0
                if titulo not in vistas:
                    vistas.append(titulo)
            if primeiro is not None and time.time() - t0 > primeiro + 4:
                break
        return primeiro, vistas
    finally:
        chrome.kill(); chrome.wait()

resultados = []
for i, carta in enumerate(manifesto):
    if so and i not in so:
        continue
    for angulo in (8, 188):   # direita e de pernas para o ar
        t, vistas = testar(i, carta, angulo)
        ok = vistas == [carta["nome"]]
        estado = "OK " if ok else ("NADA" if not vistas else "ERRO")
        linha = f"{estado} {i:2d} {carta['nome']:<20} {angulo:3d}°  " + (f"{t:4.1f}s" if t is not None else "  -  ") + (f"  viu: {', '.join(vistas)}" if not ok else "")
        print(linha, flush=True)
        resultados.append({"i": i, "nome": carta["nome"], "angulo": angulo, "tempo": t, "vistas": vistas, "ok": ok})
(SCRATCH / "resultados.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=1), encoding="utf-8")
srv.shutdown()
