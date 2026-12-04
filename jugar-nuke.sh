#!/bin/bash
# MODO NUKE: carga data\ (misil nuclear de RA2 en lugar de Bone Spirit del Nigromante).
# Diablo II + LoD (1.14) en Wine. El juego corre en ventana 800x600 (-w) y gamescope la escala a pantalla
# completa (cnc-ddraw en pantalla completa hace caer a Diablo con "Diablo II Exception"). Render=1: Direct3D, más fluido.
cd "$(dirname "$0")"
export WINEPREFIX="$PWD/wineprefix/"
# si ya hay un Diablo abierto (o su ventana de gamescope), se cierra antes para que no queden en bucle
if pgrep -x Game.exe >/dev/null || pgrep -f "^gamescope .*wine Game[.]exe" >/dev/null; then
    pkill -x Game.exe; pkill -f "^gamescope .*wine Game[.]exe"; sleep 2
    pkill -9 -x Game.exe; pkill -9 -f "^gamescope .*wine Game[.]exe"; wineserver -k 2>/dev/null; sleep 1
fi
wine reg add 'HKCU\Software\Blizzard Entertainment\Diablo II\VideoConfig' /v Render /t REG_DWORD /d 1 /f >/dev/null 2>&1
wine reg add 'HKCU\Software\Wine\AppDefaults\Game.exe\DllOverrides' /v ddraw /d builtin /f >/dev/null 2>&1
cd "wineprefix/drive_c/Diablo II"
# diagnóstico: archivos que pide el juego (nuke-archivos.log) y errores/ventanas de error/excepciones (nuke-errores.log,
# con hora; el texto de la ventana "Unrecoverable internal error" dice en qué parte del juego falló)
L="$HOME/Juegos/diablo2"
: > "$L/nuke-errores.log"
WINEDEBUG=trace+file,+relay,err+all gamescope -w 800 -h 600 -W 2720 -H 1536 -f -S fit -F linear -- wine Game.exe -w -direct -txt "$@" 2>&1 \
  | grep --line-buffered -a -v -E 'nt_to_unix_file_name.*(SFX|sfx).*not found' \
  | tee >(grep --line-buffered -a -i -E 'MessageBox|DialogBox|SetDlgItemText|err:|Halt|internal error' \
            | while IFS= read -r l; do printf '%s %s\n' "$(date +%T)" "$l"; done > "$L/nuke-errores.log") \
  | grep --line-buffered -a -i -E 'nt_to_unix_file_name.*(missiles|ra2nuke|snuk|monsters)' \
  | while IFS= read -r l; do printf '%s %s\n' "$(date +%T)" "$l"; done > "$L/nuke-archivos.log"
