#!/bin/sh
# Instala Diablo II NUKE: extrae los originales de tus juegos, arma el mod y lo copia a la carpeta de Diablo II.
# Uso: sh instalar.sh "/ruta/a/Diablo II" "/ruta/a/Red Alert 2 (con Yuri's Revenge)" [idioma=esp]
set -e
[ $# -ge 2 ] || { sed -n 2,3p "$0"; exit 1; }
for p in python3 smpq ffmpeg; do command -v $p >/dev/null || { echo "falta $p" >&2; exit 1; }; done
python3 -c "import numpy, PIL, Crypto" 2>/dev/null || { echo "falta: pip install numpy pillow pycryptodome" >&2; exit 1; }
cd "$(dirname "$0")"
python3 herramientas/extraer.py "$1" "$2" "${3:-esp}"
D2_DIR="$1" RA2_DIR="$2" sh herramientas/armar.sh
echo "Listo. Abre Diablo II con: Game.exe -direct -txt   (o usa jugar-nuke.sh en Linux con Wine)"
