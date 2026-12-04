#!/bin/sh
# Arma el mod y lo copia a data\ del juego. Uso: D2_DIR="/ruta/a/Diablo II" RA2_DIR=/ruta/a/RA2 sh armar.sh
set -e
cd "$(dirname "$0")"
python3 convertir.py "$(mktemp -d)" >/dev/null
python3 tormenta.py >/dev/null
python3 v3.py >/dev/null
python3 iconos.py >/dev/null
python3 unidad.py todas >/dev/null
python3 tablas.py
python3 textos.py
python3 sonidos.py
G="${D2_DIR:-$HOME/Juegos/diablo2/wineprefix/drive_c/Diablo II}"   # carpeta de Diablo II
# data\ del juego se reemplaza sólo si es nuestro (tiene la marca) o si no existe: nunca se pisa otro mod
if [ -e "$G/data" ] && [ ! -e "$G/data/.diablo2-nuke" ]; then
    echo "ya existe $G/data y no es de este mod: muévelo o bórralo tú primero" >&2; exit 1
fi
touch ../mod/data/.diablo2-nuke
rm -rf "$G/data"
cp -r ../mod/data "$G/"
rm -f "$G/data/global/excel/skills.bin" "$G/data/global/excel/missiles.bin" "$G/data/global/excel/sounds.bin" "$G/data/global/excel/skilldesc.bin" "$G/data/global/excel/monstats.bin" "$G/data/global/excel/monstats2.bin" "$G/data/global/excel/monsounds.bin"
echo "mod copiado"
