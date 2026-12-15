#!/bin/bash
# Instala cada parte por separado. Se puede repetir: lo que ya esté no se vuelve a bajar.
#   bash instalar.sh lerobot     LeRobot 0.7.0, en un entorno propio llamado «cubos»
#   bash instalar.sh modelo      el modelo pi0.5 entrenado (9,4 GB)
#   bash instalar.sh tokenizer   el tokenizer de Google (pide una clave de Hugging Face)
#   bash instalar.sh voz         órdenes por voz: Vosk y su modelo de español (50 MB), sin internet al usarlo
cd "$(dirname "$(readlink -f "$0")")" || exit 1
falta() { echo "✗ $*"; exit 1; }
CONDA=~/miniforge3/etc/profile.d/conda.sh
entorno() { source "$CONDA" 2>/dev/null && conda activate cubos 2>/dev/null && command -v hf >/dev/null || falta "Primero lanza: bash instalar.sh lerobot"; }

case "$1" in
lerobot)
  if [ ! -f "$CONDA" ]; then
    wget -qO /tmp/miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh &&
      bash /tmp/miniforge.sh -b -p ~/miniforge3 >/dev/null || falta "No se ha podido instalar Miniforge. ¿Hay internet?"
  fi
  source "$CONDA"
  # entorno propio: si ya hay otro LeRobot, sea la versión que sea, no se toca
  [ -d ~/miniforge3/envs/cubos ] || conda create -y -q -n cubos python=3.12 >/dev/null || falta "No se ha podido crear el entorno cubos."
  conda activate cubos || exit 1
  pip install 'lerobot[pi,feetech,dataset]==0.7.0' || falta "No se ha podido instalar LeRobot."
  echo "✓ LeRobot instalado." ;;
modelo)
  entorno
  hf download Panchesco4/pi05_so101_colores --local-dir modelo || falta "No se ha podido descargar el modelo. Vuelve a lanzar esto: sigue por donde iba."
  echo "✓ Modelo descargado." ;;
tokenizer)
  if [ ! -f tokenizer/tokenizer.json ]; then
    entorno
    read -rsp "Pega aquí la clave de Hugging Face (no se ve ni se guarda) y pulsa Enter: " HF_TOKEN; echo; export HF_TOKEN
    hf download google/paligemma-3b-pt-224 tokenizer.json tokenizer_config.json special_tokens_map.json tokenizer.model --local-dir tokenizer >/dev/null 2>&1 ||
      falta "No ha funcionado. Comprueba que has aceptado la licencia de Google y que la clave es correcta, y vuelve a lanzar esto."
  fi
  echo "✓ Tokenizer listo." ;;
voz)
  entorno
  pip install -q vosk || falta "No se ha podido instalar Vosk."
  if [ ! -d voz ]; then
    rm -rf /tmp/voz && wget -qO /tmp/voz.zip https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip &&
      python -m zipfile -e /tmp/voz.zip /tmp/voz && mv /tmp/voz/vosk-model-small-es-0.42 voz || falta "No se ha podido descargar el modelo de voz. ¿Hay internet?"
  fi
  echo "✓ Voz lista." ;;
*) falta "Di qué instalar: bash instalar.sh lerobot, modelo, tokenizer o voz" ;;
esac
