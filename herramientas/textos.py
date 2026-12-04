"""Nombres y descripciones RA2 para todo el árbol del Nigromante (y los nombres de sus invocaciones).
Escribe data/local/lng/esp/patchstring.tbl (la tabla que el juego consulta primero).
Las descripciones largas se escriben de arriba hacia abajo; el juego las guarda al revés y aquí se invierten."""
import os, csv
import tbl

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG_TBL = os.path.join(AQUI, "..", "d2", "data", "local", "lng", "esp", "patchstring.tbl")
SALIDA = os.path.join(AQUI, "..", "mod", "data", "local", "lng", "esp", "patchstring.tbl")

# habilidad (columna "skill" de skills.txt): (nombre, descripción corta, descripción larga en líneas)
HABILIDADES = {
    # --- Guerra Psíquica (maldiciones) ---
    "Amplify Damage": ("Sensor Psíquico", "maldición - los enemigos marcados reciben más daño",
                       ["maldición - un sensor psíquico marca a un grupo de",
                        "enemigos: todo el daño físico que reciben aumenta"]),
    "Dim Vision": ("Generador de Brecha", "maldición - ciega a los monstruos",
                   ["maldición - un generador de brecha cubre a los",
                    "monstruos con sombras y reduce su visión"]),
    "Weaken": ("Pulso Psíquico", "maldición - los enemigos hacen menos daño",
               ["maldición - un pulso psíquico quiebra la voluntad",
                "del enemigo y reduce el daño que inflige"]),
    "Iron Maiden": ("Cortina de Hierro", "maldición - quien ataca se hiere a sí mismo",
                    ["maldición - la cortina de hierro devuelve a los",
                     "enemigos el daño que causan cuerpo a cuerpo"]),
    "Terror": ("¡Kirov en camino!", "maldición - los monstruos huyen aterrados",
               ["maldición - el zumbido de un dirigible Kirov",
                "hace que los monstruos huyan aterrados"]),
    "Confuse": ("Dron del Caos", "maldición - el monstruo ataca a cualquiera",
                ["maldición - el gas del dron del caos enloquece",
                 "al monstruo y ataca a objetivos al azar"]),
    "Life Tap": ("Disco Flotante", "maldición - golpearlos te devuelve vida",
                 ["maldición - un disco flotante drena a los enemigos:",
                  "cada golpe que reciben te devuelve vida"]),
    "Attract": ("Magnetrón", "maldición - el monstruo atrae a todos",
                ["maldición - el magnetrón convierte al monstruo en",
                 "el blanco de todos los monstruos cercanos",
                 "no se puede anular con otra maldición"]),
    "Decrepify": ("Mutador Genético", "maldición - enemigos lentos, débiles y frágiles",
                  ["maldición - el mutador genético deforma a los",
                   "enemigos: se vuelven lentos, débiles y reciben",
                   "más daño"]),
    "Lower Resist": ("Dominador Psíquico", "maldición - destruye las resistencias",
                     ["maldición - el dominador psíquico de Yuri",
                      "anula las defensas mágicas del enemigo",
                      "y reduce todas sus resistencias"]),
    # --- Arsenal Soviético (veneno y hueso) ---
    "Teeth": ("Ráfaga Antiaérea", "dispara una ráfaga de metralla",
              ["un soldado antiaéreo dispara una ráfaga",
               "de metralla que se abre en abanico"]),
    "Bone Armor": ("Escudo de Fuerza", "un escudo de energía absorbe el daño",
                   ["levanta un escudo de fuerza aliado que",
                    "absorbe el daño cuerpo a cuerpo"]),
    "Poison Dagger": ("Toxina Virus", "tu daga envenena como el francotirador Virus",
                      ["impregna tu daga con la toxina del",
                       "francotirador Virus de Yuri"]),
    "Corpse Explosion": ("Bombas de Iván Loco", "pega una bomba a un cadáver",
                         ["Iván Loco pega una bomba a un cadáver:",
                          "explota y hiere a los enemigos cercanos"]),
    "Bone Wall": ("Control del Clima", "desata una tormenta eléctrica",
                  ["el control del clima aliado desata una",
                   "tormenta de rayos sobre la zona elegida"]),
    "Poison Explosion": ("Camión de Demolición", "un cadáver estalla en gas tóxico",
                         ["un camión de demolición estalla sobre un",
                          "cadáver y libera una nube de gas tóxico"]),
    "Bone Spear": ("Misil V3", "lanza un misil V3",
                   ["un lanzador V3 dispara un misil que",
                    "explota al impactar"]),
    "Bone Prison": ("Muro de Fortaleza", "encierra al objetivo con muros",
                    ["levanta muros de fortaleza soviéticos",
                     "alrededor del objetivo"]),
    "Poison Nova": ("Erupción del Desolador", "un anillo de radiación",
                    ["el desolador clava su cañón en el suelo",
                     "y libera un anillo de radiación"]),
    "Bone Spirit": ("Ataque Nuclear", "¡misil nuclear soviético!",
                    ["el silo soviético lanza un misil nuclear",
                     "que arrasa todo en un radio enorme"]),
    # --- Fábrica de Guerra (invocación) ---
    "Skeleton Mastery": ("Veteranía", "pasivo - mejora a drones y troopers",
                         ["pasivo - tus Terror Drones, Tesla Troopers",
                          "y unidades controladas ganan vida y daño"]),
    "Raise Skeleton": ("Terror Drone", "construye un Terror Drone",
                       ["la fábrica de guerra construye un",
                        "Terror Drone que pelea a tu lado"]),
    "Clay Golem": ("Brute", "crea un Brute que frena a sus enemigos",
                   ["el laboratorio genético de Yuri crea un",
                    "Brute: sus golpes frenan a los enemigos"]),
    "Golem Mastery": ("Planta Industrial", "mejora la vida y velocidad de tus tanques",
                      ["la planta industrial soviética mejora",
                       "la vida y la velocidad de tus unidades pesadas"]),
    "Raise Skeletal Mage": ("Tesla Trooper", "entrena un Tesla Trooper",
                            ["el cuartel entrena un Tesla Trooper",
                             "que dispara electricidad a distancia"]),
    "BloodGolem": ("Tanque Rinoceronte", "un tanque que comparte vida contigo",
                   ["la fábrica de guerra construye un",
                    "tanque Rinoceronte que comparte contigo",
                    "la vida que roba y el daño que recibe"]),
    "Summon Resist": ("Blindaje Reactivo", "pasivo - tus unidades resisten más",
                      ["pasivo - el blindaje reactivo aumenta",
                       "las resistencias de todas tus unidades"]),
    "IronGolem": ("Apocalypse", "convierte un objeto en un tanque Apocalypse",
                  ["funde un objeto metálico y construye un",
                   "tanque Apocalypse que gana sus propiedades"]),
    "FireGolem": ("Tanque Tesla", "un tanque que absorbe el fuego",
                  ["la fábrica de guerra construye un tanque",
                   "Tesla que convierte el daño de fuego en vida"]),
    "Revive": ("Control Mental", "Yuri Prime controla a un monstruo muerto",
               ["Yuri Prime toma el control mental de un",
                "monstruo caído, que vuelve a pelear a tu lado"]),
}
# pestañas del árbol (dos líneas: arriba, abajo)
PESTANAS = {"StrSklTree19": ("Guerra", "Psíquica"),
            "StrSklTree18": ("Arsenal", "Soviético"),
            "StrSklTree16": ("Fábrica", "de Guerra")}
# nombre que aparece sobre la invocación (clave NameStr de MonStats.txt)
MONSTRUOS = {"NecroSkeleton": "Terror Drone", "NecroMage": "Tesla Trooper", "ClayGolem": "Brute",
             "BloodGolem": "Tanque Rinoceronte", "IronGolem": "Apocalypse", "FireGolem": "Tanque Tesla"}


def invertir(lineas):
    return "\n".join(reversed(lineas))


def _excel(nombre):
    ruta = os.path.join(AQUI, "..", "d2", "data", "global", "excel", nombre)
    filas = list(csv.reader(open(ruta, encoding="latin-1"), delimiter="\t"))
    return filas[0], filas[1:]


def main():
    pares = tbl.leer(open(ORIG_TBL, "rb").read())
    nuevos = {}
    hs, sk = _excel("skills.txt")
    hd, de = _excel("SkillDesc.txt")
    desc = {r[0]: r for r in de}
    for r in sk:
        if r[0] not in HABILIDADES:
            continue
        d = desc[r[hs.index("skilldesc")]]
        nombre, corto, largo = HABILIDADES[r[0]]
        nuevos[d[hd.index("str name")]] = nombre
        nuevos[d[hd.index("str alt")]] = nombre
        nuevos[d[hd.index("str short")]] = corto
        nuevos[d[hd.index("str long")]] = invertir(largo)
    for k, (a, b) in PESTANAS.items():
        nuevos[k] = invertir([a, b])
    nuevos.update(MONSTRUOS)
    faltan = set(HABILIDADES) - {r[0] for r in sk}
    assert not faltan, faltan
    pares = [(k, nuevos.pop(k, v)) for k, v in pares] + sorted(nuevos.items())
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    open(SALIDA, "wb").write(tbl.escribir(pares))
    print("textos:", len(HABILIDADES), "habilidades,", len(pares), "textos en patchstring.tbl")


if __name__ == "__main__":
    main()
