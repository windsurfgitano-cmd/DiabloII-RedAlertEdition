# Diablo II NUKE

Convierte al Nigromante de **Diablo II: Lord of Destruction (1.14d)** en un comandante de **Red Alert 2 / Yuri's Revenge**:
nuke soviética, Control del Clima, misiles V3, Terror Drones, Tesla Troopers, Brute, Rinoceronte, Apocalypse y Tanque Tesla,
con los gráficos, íconos y voces originales de RA2.

Este repositorio **no contiene archivos de Blizzard ni de EA**. Las herramientas los extraen de tus propias copias de los
dos juegos y arman el mod en tu máquina.

## Qué cambia

| Habilidad original | Ahora |
| --- | --- |
| Bone Spirit | **Ataque Nuclear**: misil que cae con sirena, explosión enorme, temblor y radiación |
| Bone Wall | **Control del Clima**: tormenta eléctrica de 10 s |
| Bone Spear | **Misil V3** |
| Raise Skeleton | **Terror Drone** |
| Raise Skeletal Mage | **Tesla Trooper** |
| Clay Golem | **Brute** |
| Blood Golem | **Tanque Rinoceronte** |
| Iron Golem | **Apocalypse** |
| Fire Golem | **Tanque Tesla** |

Además las 30 habilidades del Nigromante tienen nombre, descripción, ícono y sonido de RA2 (Cortina de Hierro,
¡Kirov en camino!, Dron del Caos, Bombas de Iván Loco, Dominador Psíquico…), y todas se pueden aprender desde el nivel 1.

## Requisitos

- Diablo II + Lord of Destruction actualizado a 1.14d (los MPQ `d2data`, `d2exp`, `patch_d2`).
- Red Alert 2 con Yuri's Revenge (`ra2.mix`, `ra2md.mix`, `language.mix`, `langmd.mix`).
- Python 3 con `numpy`, `pillow` y `pycryptodome`; `smpq` y `ffmpeg`.
- Los textos se generan para la versión en español (`esp`); otros idiomas: pasa su código como tercer argumento
  (los nombres seguirán en español).

## Instalar

```sh
pip install numpy pillow pycryptodome
sh instalar.sh "/ruta/a/Diablo II" "/ruta/a/Red Alert 2"
```

Luego abre el juego con `Game.exe -direct -txt`. En Linux, `jugar-nuke.sh` es un ejemplo con Wine + gamescope.

El instalador escribe la carpeta `data\` dentro de Diablo II. Si ya tienes otro mod ahí, se detiene sin tocar nada.
Para desinstalar, borra esa carpeta `data\`.

## Cómo está hecho

Todo vive en `herramientas/`:

| Script | Qué hace |
| --- | --- |
| `extraer.py` | Saca los originales de los MPQ de Diablo y los MIX de RA2 |
| `convertir.py`, `tormenta.py`, `v3.py` | Gráficos de la nuke, la tormenta y el V3 (SHP/VXL de RA2 → DCC/DC6 de Diablo) |
| `unidad.py` | Las invocaciones: animaciones en 8 direcciones, COF y `AnimData.D2` |
| `iconos.py` | Los 30 íconos del árbol (cameos de RA2) |
| `tablas.py` | Habilidades, misiles, monstruos (`skills.txt`, `Missiles.txt`, `MonStats.txt`…) |
| `textos.py` | Nombres y descripciones (`patchstring.tbl`) |
| `sonidos.py` | Voces y sonidos de RA2 (`Sounds.txt`, `MonSounds.txt`) |
| `armar.sh` | Corre todo y copia el resultado al juego |
| `mix.py`, `shp.py`, `vxl.py`, `audio.py`, `dcc.py`, `dc6.py`, `tbl.py` | Lectores/escritores de los formatos de ambos juegos |

Los valores del juego (daño, radio, duración de la tormenta, tiempo de caída de la nuke) están al principio de
`herramientas/tablas.py`.

## Licencia

Los scripts son MIT. Diablo II es © Blizzard Entertainment; Red Alert 2 y Yuri's Revenge son © Electronic Arts.
Proyecto de fans, sin fines de lucro y sin relación con esas empresas.
