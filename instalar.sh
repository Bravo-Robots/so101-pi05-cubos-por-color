#!/bin/bash
# Instala LeRobot 0.7.0 y descarga el modelo y el tokenizer. Se salta lo que ya esté.   Uso: bash instalar.sh
cd "$(dirname "$(readlink -f "$0")")" || exit 1
falta() { echo "✗ $*"; exit 1; }
CONDA=~/miniforge3/etc/profile.d/conda.sh

echo "1/3 · LeRobot"
if [ ! -f "$CONDA" ]; then
  wget -qO /tmp/miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh &&
    bash /tmp/miniforge.sh -b -p ~/miniforge3 >/dev/null || falta "No se ha podido instalar Miniforge. ¿Hay internet?"
fi
source "$CONDA"
[ -d ~/miniforge3/envs/lerobot ] || conda create -y -q -n lerobot python=3.12 >/dev/null || falta "No se ha podido crear el entorno lerobot."
conda activate lerobot || exit 1
V=$(python -c 'from importlib.metadata import version; print(version("lerobot"))' 2>/dev/null)
[ -z "$V" ] || [ "$V" = 0.7.0 ] || falta "El entorno lerobot tiene la versión $V y hace falta la 0.7.0. No la cambio por si la usas para otra cosa."
pip install -q 'lerobot[pi,feetech,dataset]==0.7.0' || falta "No se ha podido instalar LeRobot."

echo "2/3 · Modelo (9,4 GB)"
hf download Panchesco4/pi05_so101_colores --local-dir modelo >/dev/null || falta "No se ha podido descargar el modelo. Vuelve a lanzar esto: sigue por donde iba."

echo "3/3 · Tokenizer de Google"
bajar() { hf download google/paligemma-3b-pt-224 tokenizer.json tokenizer_config.json special_tokens_map.json tokenizer.model --local-dir tokenizer >/dev/null 2>&1; }
if [ ! -f tokenizer/tokenizer.json ] && ! bajar; then
  echo "Google pide aceptar su licencia, una sola vez y gratis:"
  echo "  a) Entra con tu cuenta de Hugging Face en https://huggingface.co/google/paligemma-3b-pt-224 y acéptala."
  echo "  b) Crea una clave de tipo «Read» en https://huggingface.co/settings/tokens y cópiala."
  read -rsp "Pega aquí la clave (no se ve ni se guarda) y pulsa Enter: " HF_TOKEN; echo; export HF_TOKEN
  bajar || falta "No ha funcionado. Comprueba que has aceptado la licencia y que la clave es correcta, y vuelve a lanzar esto."
fi
echo "✓ Todo instalado."
