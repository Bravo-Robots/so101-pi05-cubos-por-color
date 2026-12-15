"""Panel de órdenes: eliges o escribes un color y el robot lleva ese cubo a su recuadro, sin relanzar el programa.
Se abre con:  bash iniciar.sh     (http://127.0.0.1:8770, solo desde este equipo)
Lanza lerobot-rollout --interactive=true (modelo y brazo siempre conectados) y le escribe las órdenes. Autoprueba: --probar
Secuencias («rojo, azul y verde»): pasa al siguiente cubo cuando ve, por el brazo, que ha dejado el anterior.
Voz: botón Hablar; Vosk la pasa a texto en este ordenador, sin internet (bash instalar.sh voz). Parar no va por voz.
"""
import json, os, re, signal, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

URL = "http://127.0.0.1:8770"
PIEZAS = {"BRAZO": "Brazo", "PINZA": "Cámara de la pinza", "ARRIBA": "Cámara de arriba"}   # su ruta llega en la variable de entorno
COLORES = {"red": "rojo|roja|red", "blue": "azul|blue", "green": "verde|green", "yellow": "amarillo|amarilla|yellow"}
# Fin de un cubo, sacado de las 100 demos (posiciones calibradas de hombro, codo y pinza; acierta en 94, las otras 6 se cortaron
# antes de volver): se aleja de reposo, agarra (pinza entre 5 y 17) 1 s seguido y vuelve cerca de reposo con la pinza cerrada.
LEJOS, CERCA, AGARRE, CERRADA = 20, 16, (5, 17), 8
VOZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voz")
# Vosk solo elige entre estas palabras: casi no se equivoca y si oye otra cosa no se inventa un color
PALABRAS = sorted({w for p in COLORES.values() for w in p.split("|") if w not in COLORES} | {"y", "luego", "después", "primero", "el", "la", "cubo", "coge", "[unk]"})


def colores_de(texto):
    """Los colores que nombra el texto, en el orden en que salen. El modelo recibe siempre la frase con la que entrenó."""
    t = texto.lower()
    return [k for _, k in sorted((m.start(), k) for k, p in COLORES.items() for m in re.finditer(rf"\b({p})\b", t))]


def cargar_voz():
    """El modelo de Vosk, o None si falta (el panel funciona igual, sin voz)."""
    try:
        import vosk
        vosk.SetLogLevel(-1)
        return vosk.Model(VOZ) if os.path.isdir(VOZ) else None
    except ImportError:
        return None


def texto_de_voz(modelo, pcm, frecuencia):
    import vosk
    r = vosk.KaldiRecognizer(modelo, frecuencia, json.dumps(PALABRAS, ensure_ascii=False))
    r.AcceptWaveform(pcm)
    return json.loads(r.FinalResult())["text"].replace("[unk]", "").strip()


def conexiones():
    return {n: os.path.exists(os.environ.get(v, "")) for v, n in PIEZAS.items()}


class Panel:
    """Estados: esperando (falta enchufar algo) → conectando → listo (en reposo) ⇄ marcha → volviendo → listo · error · cerrado"""

    def __init__(self, escribir):
        self.escribir, self.estado, self.color, self.pendiente, self.motivo, self.lock = escribir, "esperando", None, [], "", threading.Lock()

    def _arrancar(self):
        c = self.pendiente.pop(0)
        self.estado, self.color, self.inicio, self.lejos, self.agarrado, self.desde = "marcha", c, None, False, False, None
        self.escribir(f"/subtask Pick up the {c} cube and place it in the {c} square\n/start\n")

    def brazo(self, hombro, codo, pinza, t):
        """Una lectura del brazo (t en segundos). Si ya ha dejado el cubo y hay más en la secuencia, vuelve a reposo y sigue."""
        with self.lock:
            if self.estado != "marcha" or not self.pendiente:   # un solo color: sigue como siempre, hasta que el usuario quiera
                return
            self.inicio = self.inicio or (hombro, codo)   # la primera lectura tras /start es la pose de reposo
            d = max(abs(hombro - self.inicio[0]), abs(codo - self.inicio[1]))
            self.lejos |= d > LEJOS
            sigue, dura = ((d < CERCA and pinza < CERRADA), 0.2) if self.agarrado else ((self.lejos and AGARRE[0] < pinza < AGARRE[1]), 1.0)
            if not sigue:
                self.desde = None
            elif self.desde is None:
                self.desde = t
            elif t - self.desde >= dura:
                if self.agarrado:
                    self._volver()
                self.agarrado, self.desde = True, None

    def _volver(self):   # a reposo: de ahí salen todas las grabaciones con las que aprendió
        self.estado = "volviendo"
        self.escribir("/reset\n")

    def orden(self, colores):
        """Uno o varios colores; una orden nueva sustituye a lo que quedaba pendiente."""
        with self.lock:
            if self.estado not in ("listo", "marcha", "volviendo"):
                return
            self.pendiente = list(colores)
            if self.estado == "listo":
                self._arrancar()
            elif self.estado == "marcha":
                self._volver()

    def parar(self):
        with self.lock:
            self.pendiente = []
            if self.estado == "marcha":
                self._volver()

    def cerrar(self):
        with self.lock:
            self.pendiente = []
            if self.estado == "esperando":
                self.estado = "cerrado"
            self.escribir("/stop\n")

    def linea(self, t):
        """Lo que dice lerobot-rollout por su salida (rollout/interactive.py, LeRobot 0.7.0), más las líneas ESTADO de rollout()."""
        if t.startswith("ESTADO "):
            return self.brazo(*map(float, t.split()[1:4]), time.monotonic())
        with self.lock:
            if t.startswith("Interactive rollout session"):
                self.estado = "listo"
            elif t.startswith("Robot reset"):
                self.estado, self.color = "listo", None
                if self.pendiente:
                    self._arrancar()
            elif t.startswith(("Reset FAILED", "Robot paused", "Inference engine failed", "Rollout strategy failed")):
                self.estado, self.pendiente = "error", []
            elif t.startswith("✗"):   # comprobaciones de iniciar.sh
                self.estado, self.motivo = "error", t[1:].strip()


HTML = """<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Órdenes al robot</title><style>
:root{--bg:#0f1115;--panel:#171a21;--line:#262a33;--text:#e6e8ec;--mute:#8b919c}
*{box-sizing:border-box}body{margin:0 auto;max-width:760px;padding:28px 20px;background:var(--bg);color:var(--text);font:17px/1.4 system-ui,sans-serif}
#estado{font-size:30px;font-weight:700;min-height:84px}#estado small{display:block;font-size:16px;font-weight:400;color:var(--mute)}
#con{display:flex;flex-wrap:wrap;gap:8px 22px;font-size:16px}#con .no{color:#ff8a8f;font-weight:700}#con .si{color:#5fd39a}
.c{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:18px 0}
button{font:inherit;font-weight:700;border:4px solid transparent;border-radius:16px;padding:14px 18px;cursor:pointer;background:var(--line);color:var(--text)}
.c button{font-size:28px;padding:38px 0;color:#fff}.c button.on{border-color:#fff}button:disabled{opacity:.35;cursor:default}
button:focus-visible,input:focus-visible{outline:3px solid #fff;outline-offset:3px}
#red{background:#c9343a}#blue{background:#2f62d9}#green{background:#217a50}#yellow{background:#f5c124;color:#1a1400}
form,.f{display:flex;gap:10px;margin-top:12px}input{flex:1;min-width:0;font:inherit;padding:14px;border-radius:16px;border:1px solid var(--line);background:var(--panel);color:var(--text)}
#voz{background:#3a3f4b}#voz[aria-pressed=true]{background:#c9343a}#parar{flex:1;background:#e6e8ec;color:#0f1115;font-size:22px}
</style><div id="estado" role="status"></div><div id="con"></div>
<div class="c"><button id="red">Rojo</button><button id="blue">Azul</button><button id="green">Verde</button><button id="yellow">Amarillo</button></div>
<form id="f"><button type="button" id="voz" aria-pressed="false">🎤 Hablar</button><input id="t" aria-label="Orden escrita" placeholder="O escríbelo: azul, o rojo, azul y verde" autocomplete="off"><button>Enviar</button></form>
<div class="f"><button id="parar">Parar y volver a reposo</button><button id="cerrar">Cerrar</button></div>
<script>
const $=i=>document.getElementById(i),N={red:"rojo",blue:"azul",green:"verde",yellow:"amarillo"};let aviso="",hasta=0,ult={};
const E={esperando:["Falta conectar algo","Enchufa lo que sale en rojo y sigo solo"],conectando:["Conectando…","Cargando el modelo. Tarda un minuto o dos"],listo:["Listo","Elige un color, escríbelo o dilo"],volviendo:["Volviendo a reposo",""],
 error:["Se ha parado por un error","Aparta las manos, pulsa Cerrar (el brazo puede caer) y vuelve a lanzar iniciar.sh"],cerrado:["Cerrado","Ya puedes cerrar esta ventana"]};
async function post(r,d={}){const x=await(await fetch(r,{method:"POST",body:d instanceof Blob?d:JSON.stringify(d)})).json();aviso=x.error||(x.oido?"He oído: «"+x.oido+"»":"");hasta=Date.now()+4000;ver()}
let oye=null;  // graba hasta 1 s de silencio después de hablar (máx. 8 s) y manda el audio en PCM de 16 bits
async function hablar(){if(oye)return oye();let m;try{m=await navigator.mediaDevices.getUserMedia({audio:true})}catch{aviso="No hay micrófono o no se ha dado permiso";hasta=Date.now()+4000;return ver()}
 const ac=new AudioContext(),n=ac.createScriptProcessor(4096,1,1),trozos=[],t0=Date.now();let habla=0,ult=0;
 oye=()=>{n.disconnect();m.getTracks().forEach(t=>t.stop());ac.close();oye=null;$("voz").textContent="🎤 Hablar";$("voz").setAttribute("aria-pressed","false");
  if(!habla)return;const pcm=new Int16Array(trozos.reduce((a,b)=>a+b.length,0));let i=0;for(const b of trozos)for(const v of b)pcm[i++]=Math.max(-1,Math.min(1,v))*32767;
  post("/voz?hz="+ac.sampleRate,new Blob([pcm.buffer]))};
 n.onaudioprocess=e=>{const b=e.inputBuffer.getChannelData(0).slice(),now=Date.now();trozos.push(b);if(Math.sqrt(b.reduce((a,v)=>a+v*v,0)/b.length)>.02){habla=1;ult=now}
  if((habla&&now-ult>1000)||now-t0>8000||(!habla&&now-t0>5000))oye()};
 ac.createMediaStreamSource(m).connect(n);n.connect(ac.destination);$("voz").textContent="● Escuchando…";$("voz").setAttribute("aria-pressed","true")}
$("voz").onclick=hablar;
async function ver(){let s;try{s=await(await fetch("/estado")).json()}catch{s=ult.estado=="error"?ult:{estado:"cerrado"}}ult=s;
 let [a,b]=s.estado=="marcha"?["Voy a por el "+N[s.color],"Cuando lo deje, elige otro color o pulsa Parar"]:E[s.estado];
 if(s.estado=="error"&&s.motivo)b=s.motivo;if(s.pendiente?.length)b="Después: "+s.pendiente.map(c=>N[c]).join(", ");if(Date.now()<hasta&&aviso)b=aviso;
 $("estado").replaceChildren(a,Object.assign(document.createElement("small"),{textContent:b}));
 if(s.conexiones)$("con").replaceChildren(...Object.entries(s.conexiones).map(([n,v])=>Object.assign(document.createElement("span"),{className:v?"si":"no",textContent:(v?"✓ ":"✗ ")+n+(v?"":": sin conexión")})));
 const ok=["listo","marcha","volviendo"].includes(s.estado);
 $("voz").disabled=!ok&&!oye;for(const c in N){$(c).disabled=!ok;$(c).classList.toggle("on",(s.pendiente?.[0]||s.color)==c)}
 $("parar").disabled=!ok||s.estado=="listo"}
for(const c in N)$(c).onclick=()=>post("/orden",{texto:c});
$("f").onsubmit=e=>{e.preventDefault();post("/orden",{texto:$("t").value});$("t").value=""};
$("parar").onclick=()=>post("/parar");$("cerrar").onclick=()=>post("/cerrar");setInterval(ver,400);ver()
</script></html>"""


class H(BaseHTTPRequestHandler):
    panel = voz = None

    def log_message(self, *a):
        pass

    def responder(self, code, body, tipo="application/json"):
        self.send_response(code); self.send_header("Content-Type", tipo + "; charset=utf-8"); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body.encode())

    def do_GET(self):
        if self.path == "/estado":
            p = self.panel
            return self.responder(200, json.dumps({"estado": p.estado, "color": p.color, "pendiente": p.pendiente, "motivo": p.motivo, "conexiones": conexiones()}))
        self.responder(200, HTML, "text/html") if self.path == "/" else self.responder(404, "{}")

    def do_POST(self):
        if self.headers.get("Origin") != URL:   # otras webs abiertas en el navegador no pueden mover el brazo
            return self.responder(403, "{}")
        n = int(self.headers.get("Content-Length", 0))
        if n > 4_000_000:   # 8 s de audio a 48 kHz son 0,8 MB
            return self.responder(413, "{}")
        cuerpo = self.rfile.read(n)
        if self.path.startswith("/voz?hz="):
            if not self.voz:
                return self.responder(400, json.dumps({"error": "Falta la voz. Para tenerla: bash instalar.sh voz"}))
            oido = texto_de_voz(self.voz, cuerpo, int(self.path.split("=", 1)[1]))
            if not colores_de(oido):
                return self.responder(400, json.dumps({"error": f"No te he entendido{f' («{oido}»)' if oido else ''}. Di uno o varios colores"}))
            self.panel.orden(colores_de(oido))
            return self.responder(200, json.dumps({"oido": oido}))
        d = json.loads(cuerpo or b"{}")
        if self.path == "/orden":
            c = colores_de(str(d.get("texto", "")))
            if not c:
                return self.responder(400, json.dumps({"error": "Dime uno o varios colores: rojo, azul, verde o amarillo"}))
            self.panel.orden(c)
        elif self.path == "/parar":
            self.panel.parar()
        elif self.path == "/cerrar":
            self.panel.cerrar()
        self.responder(200, "{}")


def probar():
    assert colores_de("Coge el cubo AZUL") == ["blue"] and colores_de("grab the red one") == ["red"] and colores_de("la amarilla") == ["yellow"]
    assert colores_de("rojo, azul y verde") == ["red", "blue", "green"] and colores_de("Verde y luego ROJO") == ["green", "red"]
    assert colores_de("coge eso") == [] and colores_de("enredado") == []
    s = []; p = Panel(s.append)
    p.orden(["red"]); assert not s                                           # conectando: no se mueve
    p.linea("Interactive rollout session — x"); p.orden(["red"]); assert "red cube" in s[-1] and s[-1].endswith("/start\n")
    p.brazo(0, 0, 2, 0); p.brazo(80, 60, 12, 1); p.brazo(80, 60, 12, 3); p.brazo(0, 0, 2, 4); p.brazo(0, 0, 2, 5); assert len(s) == 1   # un solo color: no vuelve solo
    p.orden(["blue"]); assert s[-1] == "/reset\n"                            # otro color en marcha: primero a reposo
    p.orden(["green"]); assert len(s) == 2                                   # cambia de idea mientras vuelve: vale la última
    p.linea("Robot reset — x"); assert "green cube" in s[-1]
    p.orden(["red"]); p.parar(); p.linea("Robot reset — x"); assert p.estado == "listo" and s[-1] == "/reset\n"   # Parar anula lo pendiente
    # secuencia: pasa al siguiente cuando ha dejado el cubo, sin límite de tiempo
    def ciclo(*lecturas, t0=[100]):   # (hombro, codo, pinza) cada 0,1 s
        for x in lecturas:
            t0[0] += 0.1; p.brazo(*x, t0[0])
    reposo, abre, agarra, vacia = (0, 0, 2), (90, 70, 28), (90, 70, 11), (90, 70, 1.5)
    s.clear(); p.orden(["red", "blue", "green"]); assert "red cube" in s[-1] and p.pendiente == ["blue", "green"]
    ciclo(*[reposo] * 3, *[(10, 8, 14)] * 15, *[abre] * 20); assert len(s) == 1      # pinza a medias cerca de reposo: aún no ha agarrado
    ciclo(*[vacia] * 5, *[abre] * 10, *[agarra] * 5, *[abre] * 5); assert len(s) == 1   # falla y reintenta: ni medio segundo agarrado
    ciclo(*[agarra] * 600, *[abre] * 5, (40, 30, 2), (40, 30, 2)); assert len(s) == 1    # 1 min con el cubo y suelta lejos: aún no ha vuelto
    ciclo(*[(5, 3, 2)] * 4); assert s[-1] == "/reset\n"; p.linea("Robot reset — x"); assert "blue cube" in s[-1]
    ciclo(*[reposo] * 3, *[agarra] * 12, *[(4, 2, 5)] * 4); p.linea("Robot reset — x"); assert "green cube" in s[-1] and not p.pendiente
    ciclo(*[reposo] * 3, *[agarra] * 12, *[reposo] * 5); assert len(s) == 5 and p.estado == "marcha"   # el último: se queda como un solo color
    p.parar(); p.linea("Robot reset — x")
    p.orden(["red", "blue"]); p.parar(); ciclo(*[reposo] * 3, *[agarra] * 12, *[reposo] * 5); p.linea("Robot reset — x"); assert p.estado == "listo" and not p.pendiente
    p.orden(["red"]); p.orden(["blue"]); n = len(s); p.linea("Reset FAILED — x"); p.orden(["red"]); assert len(s) == n and p.estado == "error"
    assert all(w in PALABRAS for p in COLORES.values() for w in p.split("|") if w not in COLORES)   # Vosk puede decir cada color
    modelo = cargar_voz()
    if modelo:   # con la voz instalada: un segundo de silencio no es ningún color
        assert colores_de(texto_de_voz(modelo, bytes(32000), 16000)) == []
    print("panel OK" + ("" if modelo else " (sin voz instalada: no se ha probado Vosk)"))


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 8770), H)   # antes que el robot: si ya hay un panel abierto, falla aquí
    p = None

    def escribir(t):
        try:
            p.stdin.write(t); p.stdin.flush()
        except (AttributeError, BrokenPipeError, ValueError):   # aún no ha arrancado o ya se estaba cerrando
            pass

    H.panel, H.voz = Panel(escribir), cargar_voz()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    webbrowser.open(URL)
    while not all(conexiones().values()):
        if H.panel.estado == "cerrado": return
        time.sleep(0.5)
    H.panel.estado = "conectando"
    signal.signal(signal.SIGINT, lambda *a: None)   # Ctrl+C le llega también a lerobot-rollout, que vuelve a reposo y cierra
    p = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    for t in p.stdout:
        if not t.startswith("ESTADO "):
            print(t, end="", flush=True)
        H.panel.linea(t)
    r = p.wait()
    H.panel.estado = "error" if r or H.panel.estado == "error" else "cerrado"
    time.sleep(1.5)   # que la página llegue a enseñar el estado final
    sys.exit(r)


def rollout(args):
    """lerobot-rollout, más una línea «ESTADO hombro codo pinza» cada 0,1 s: LeRobot 0.7.0 no dice cuándo ha dejado el cubo."""
    from lerobot.robots.so_follower.so_follower import SOFollower
    from lerobot.scripts.lerobot_rollout import main as lerobot_rollout
    leer, ultima = SOFollower.get_observation, [0.0]

    def get_observation(self):
        o = leer(self)
        if time.monotonic() - ultima[0] >= 0.1:
            ultima[0] = time.monotonic()
            print(f"ESTADO {o['shoulder_lift.pos']:.1f} {o['elbow_flex.pos']:.1f} {o['gripper.pos']:.1f}", flush=True)
        return o

    SOFollower.get_observation = get_observation
    sys.argv = ["lerobot-rollout", *args]
    lerobot_rollout()


if __name__ == "__main__":
    a = sys.argv[1:]
    probar() if a == ["--probar"] else rollout(a[1:]) if a[:1] == ["--rollout"] else main()
