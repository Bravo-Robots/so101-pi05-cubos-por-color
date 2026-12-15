#!/bin/bash
# Enciende el robot y abre el panel de colores.   Uso: bash iniciar.sh
# La primera vez, o si cambias las cámaras de puerto USB:   bash iniciar.sh conectar
# Si avisa de que la calibración no es la de este proyecto:   bash iniciar.sh calibrar
cd "$(dirname "$(readlink -f "$0")")" || exit 1

BRAZO=/dev/serial/by-id/usb-1a86_USB_Single_Serial_5B3E090058-if00   # este brazo concreto: es el de calibracion/seguidor.json
EXPOSICION_PINZA=80   # la misma con la que se grabó; la cámara de arriba va en automático
V4L=/dev/v4l/by-path

falta() { echo "✗ $*"; exit 1; }
camaras() { ls $V4L/*-video-index0 2>/dev/null | grep -v 'usbv[0-9]' | sort; }
buscar() {   # las dos cámaras son idénticas (mismo número de serie): solo se distinguen por el puerto USB
  local antes nueva
  while true; do
    read -rp "Desenchufa la cámara $1 y pulsa Enter... "; sleep 1; antes=$(camaras)
    read -rp "Enchúfala donde se vaya a quedar y pulsa Enter... "; sleep 2
    nueva=$(comm -13 <(echo "$antes") <(camaras))
    [ -n "$nueva" ] && [ "$(echo "$nueva" | wc -l)" = 1 ] && break
    echo "No la he visto aparecer. Otra vez:"
  done
  CAMARA=$nueva
}
conectar() {
  buscar "DE LA PINZA"; PINZA=$CAMARA
  buscar "DE ARRIBA"; ARRIBA=$CAMARA
  printf 'PINZA=%q\nARRIBA=%q\n' "$PINZA" "$ARRIBA" > ajustes.env
  echo "✓ Guardado. Deja cada cámara siempre en ese puerto (ponles pegatinas: PINZA y ARRIBA)."
}
if [ "$1" = conectar ]; then conectar; exit; fi
[ -f ajustes.env ] || conectar
source ajustes.env

[ -f modelo/model.safetensors ] || falta "Falta el modelo. Lanza: bash instalar.sh modelo"
[ -f tokenizer/tokenizer.json ] || falta "Falta el tokenizer. Lanza: bash instalar.sh tokenizer"
sed -Ei "s#\"(google/paligemma-3b-pt-224|/[^\"]*/tokenizer)\"#\"$PWD/tokenizer\"#" modelo/*.json   # el modelo guarda la ruta completa: se pone la de esta carpeta
id -nG | grep -qw dialout || falta "Sin permiso para usar el brazo: sudo usermod -aG dialout \$USER, y reinicia."
source ~/miniforge3/etc/profile.d/conda.sh && conda activate cubos || falta "Falta LeRobot. Lanza: bash instalar.sh lerobot"

if [ "$1" = calibrar ]; then   # vuelve a grabar en los motores la calibración del repositorio
  [ -e "$BRAZO" ] && [ -f calibracion/seguidor.json ] || falta "No veo el brazo, o falta calibracion/seguidor.json."
  read -rp "Sujeta el brazo con la mano, porque se queda sin fuerza, y pulsa Enter... "
  echo | lerobot-calibrate --robot.type=so101_follower --robot.port="$BRAZO" --robot.id=seguidor --robot.calibration_dir=calibracion ||
    falta "No se ha podido. Revisa que la fuente del brazo esté encendida."   # echo = el Enter que pide LeRobot para usar el archivo
  echo "✓ Calibración puesta."; exit
fi

# El panel se abre ya, espera a que brazo y cámaras estén enchufados y entonces lanza «iniciar.sh robot»
if [ "$1" != robot ]; then BRAZO=$BRAZO PINZA=$PINZA ARRIBA=$ARRIBA exec python panel.py bash iniciar.sh robot; fi

python - "$BRAZO" "$PINZA" "$ARRIBA" $EXPOSICION_PINZA <<'PY' || exit 1
import cv2, os, sys
from pathlib import Path
from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig
brazo, pinza, arriba, exp = sys.argv[1:]
for nombre, ruta in (("de la pinza", pinza), ("de arriba", arriba)):
    c = cv2.VideoCapture(os.path.realpath(ruta), cv2.CAP_V4L2)
    c.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1 if ruta == pinza else 3)
    if ruta == pinza: c.set(cv2.CAP_PROP_EXPOSURE, int(exp))
    ok = c.read()[0]; c.release()
    if not ok: sys.exit(print(f"✗ La cámara {nombre} no da imagen. Desenchúfala y vuelve a enchufarla en el mismo puerto.") or 1)
robot = SO101Follower(SO101FollowerConfig(port=brazo, id="seguidor", calibration_dir=Path("calibracion")))
try:   # el USB se ve aunque el brazo no tenga corriente: hay que preguntar a los motores
    robot.bus.connect(); calibrado = robot.is_calibrated; robot.bus.disconnect(False)
except Exception as e:
    print(e, file=sys.stderr); sys.exit(print("✗ El brazo no responde. Revisa que su fuente esté enchufada y encendida.") or 1)
if not calibrado:   # sin esto LeRobot preguntaría por la terminal y el panel se quedaría esperando
    sys.exit(print("✗ La calibración del brazo no es la de este proyecto. Cierra el panel y lanza: bash iniciar.sh calibrar") or 1)
PY

camara() { echo "{type: opencv, index_or_path: $(readlink -f "$1"), width: 640, height: 480, fps: 30, fourcc: MJPG}"; }
# sync: ejecuta 50 pasos, vuelve a mirar y calcula. El modo rtc sin RTC repetiría 1 s de movimiento en cada bloque. HF_HUB_OFFLINE: no necesita internet.
HF_HUB_OFFLINE=1 exec python panel.py --rollout --strategy.type=base --policy.path=modelo --policy.device=cuda \
  --inference.type=sync \
  --robot.type=so101_follower --robot.port="$BRAZO" --robot.id=seguidor --robot.calibration_dir=calibracion \
  --robot.cameras="{ pinza: $(camara "$PINZA"), arriba: $(camara "$ARRIBA") }" \
  --rename_map='{"observation.images.arriba": "observation.images.base_0_rgb", "observation.images.pinza": "observation.images.left_wrist_0_rgb"}' \
  --task=panel --interactive=true --play_sounds=false --fps=30 --interpolation_multiplier=2
