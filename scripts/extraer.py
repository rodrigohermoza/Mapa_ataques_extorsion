"""Convierte titulares (data/raw/noticias.jsonl) en hechos (data/processed/ataques.csv). Sin IA.

Pasos: filtrar relevantes → extraer distrito, empresa, rol, desenlace, unidad → agrupar
notas del mismo hecho (fecha ±2 días, mismo distrito, empresa compatible).

Uso: python3 -I scripts/extraer.py
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ubicar import NOMBRES_PILA  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "data" / "raw" / "noticias.jsonl"
SALIDA_NOTAS = RAIZ / "data" / "processed" / "notas_clasificadas.csv"
SALIDA = RAIZ / "data" / "processed" / "ataques.csv"


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


# --- Distritos de Lima Metropolitana y Callao (+ alias de la prensa) -----------------
DISTRITOS = {
    "Ancón": ["ancon"], "Ate": ["ate", "ate vitarte", "vitarte", "huaycan", "santa clara"],
    "Barranco": ["barranco"], "Breña": ["brena"], "Carabayllo": ["carabayllo"],
    "Chaclacayo": ["chaclacayo"], "Chorrillos": ["chorrillos"], "Cieneguilla": ["cieneguilla"],
    "Comas": ["comas"], "El Agustino": ["el agustino"], "Independencia": ["independencia"],
    "Jesús María": ["jesus maria"], "La Molina": ["la molina"], "La Victoria": ["la victoria", "gamarra"],
    "Cercado de Lima": ["cercado de lima", "cercado", "centro de lima", "barrios altos", "avenida abancay",
                        "av. abancay", "plaza dos de mayo"],
    "Lince": ["lince"], "Los Olivos": ["los olivos"],
    "Lurigancho-Chosica": ["chosica", "lurigancho-chosica", "huachipa", "cajamarquilla"],
    "Lurín": ["lurin"], "Magdalena del Mar": ["magdalena"], "Miraflores": ["miraflores"],
    "Pachacámac": ["pachacamac", "manchay"], "Pucusana": ["pucusana"], "Pueblo Libre": ["pueblo libre"],
    "Puente Piedra": ["puente piedra"], "Punta Hermosa": ["punta hermosa"], "Punta Negra": ["punta negra"],
    "Rímac": ["rimac"], "San Bartolo": ["san bartolo"], "San Borja": ["san borja"],
    "San Isidro": ["san isidro"], "San Juan de Lurigancho": ["san juan de lurigancho", "sjl"],
    "San Juan de Miraflores": ["san juan de miraflores", "sjm"], "San Luis": ["san luis"],
    "San Martín de Porres": ["san martin de porres", "smp"], "San Miguel": ["san miguel"],
    "Santa Anita": ["santa anita"], "Santa María del Mar": ["santa maria del mar"], "Santa Rosa": ["santa rosa"],
    "Santiago de Surco": ["surco", "santiago de surco"], "Surquillo": ["surquillo"],
    "Villa El Salvador": ["villa el salvador", "ves"], "Villa María del Triunfo": ["villa maria del triunfo", "vmt"],
    "Callao": ["callao", "minka"], "Bellavista": ["bellavista"], "Carmen de la Legua": ["carmen de la legua"],
    "La Perla": ["la perla"], "La Punta": ["la punta"], "Ventanilla": ["ventanilla"], "Mi Perú": ["mi peru"],
}
# los alias más largos primero ("san juan de miraflores" antes que "miraflores")
ALIAS = sorted(((a, d) for d, al in DISTRITOS.items() for a in al), key=lambda x: -len(x[0]))

# ojo: no poner países (hay avenidas Argentina, Colombia, México en Lima)
FUERA_DE_LIMA = re.compile(r"\b(trujillo|piura|chiclayo|arequipa|tumbes|chimbote|huancayo|cusco|ica|"
                           r"huanuco|la libertad|lambayeque|sullana|huaral|huacho|canete|chincha|"
                           r"pisco|tacna|puno|ayacucho|cajamarca|iquitos|pucallpa|ecuador|"
                           r"interprovincial|huaraz|con destino a|jicamarca|"
                           r"huarochiri|san antonio de chaclla)\b")
# "Av. Arequipa", "Jr. Cusco": avenidas de Lima con nombre de ciudad (revisión 2026-12-07)
VIA_CIUDAD = re.compile(r"\b(?:av\.?|avenida|jr\.?|jiron|calle|ovalo|paradero|plaza)\s+(?:de\s+)?\w+")
TRANSPORTE = re.compile(r"\b(bus|buses|combi|combis|custer|coaster|colectivo|colectivos|colectivero|colectiveros|omnibus|microbus|"
                        r"chofer|choferes|chofere?s?|cobrador|cobradora|cobradores|conductor|conductora|conductores|"
                        r"transportista|transportistas|"
                        r"empresa de transportes?|transporte publico|unidad de transporte|linea)\b")
ATAQUE = re.compile(r"(balea|balean|balacera|balazo|baleado|baleada|dispar|asesin|acribill|atentado|"
                    r"explosiv|dinamita|bomba|atac|ataq|sicari|matan|mataron|incendian|incendiaron|"
                    r"a tiros|abatid|ejecut|quema|quemaron|tirote|granada|molotov|abren fuego|abrieron fuego|"
                    r"detonan|detonaron|incendio provocado)")
ACCIDENTE = re.compile(r"(accidente|choque|chocan|choca |volcadura|vuelca|despiste|colisi|atropell|embiste|"
                       r"inundacion|atascado|hundido|sin frenos|piedras|pedrada|\bpalo\b|orquesta|cumbia|agrupacion|"
                       r"armonia 10|tropical|cantantes|musicos|durante robo|asalto|asaltan|robo a)")
NO_HECHO = re.compile(r"(captur|detien|detenid|\bcaen?\b|desarticul|prision|condena|intervien|"
                      r"cifras|estadistic|\bpollada\b|"
                      r"\bcongreso\b|ministro|ministerio|premier|presidente|opinion|editorial|metro de lima|del metro|"
                      r"\bcomo\b.*\?|\bque se sabe\b|\bquienes son\b|homenaje|velorio|sepelio|despiden|"
                      r"policia (?:detuvo|identifica|captura)|mininter|plan escudo|patrullaje|"
                      # "así fue" y "cámaras captan" se quitaron (D-23): suelen ser el titular del propio ataque
                      r"audios|revelan|asi coordinan|videos? del|"
                      r"\b(?:dos|tres|cuatro|cinco) (?:atentados|ataques)|doble atentado|ultimas 24 horas|"
                      r"fin de semana sangrient|en lo que va del|en lo que va de|"
                      r"gerente|dirigente|jalador|vigilante|mototaxi|"
                      # seguimiento: paros, reanudaciones, balances (revisión 2026-12-07)
                      r"acatan paro|paro de transport|paralizan|paralizacion|retoman|reanudan|"
                      r"suspenden? (?:el )?servicio|suspenden? (?:sus )?operaciones|mapa de la violencia|"
                      r"barristas|hinchas)")
# "Balean bus en Lurín a un día del paro", "asesinan a vigilante de la W": el ataque es la noticia (P-18)
CONTEXTO = re.compile(r"(acatan paro|paro de transport|paralizan|paralizacion|vigilante)")
ATAQUE_CLARO = re.compile(r"\b(balean|atacan a balazos|atacado a balazos|asesinan|matan|disparan|acribillan)\b")
LESION = re.compile(r"(herid|hieren|hirieron|lesion|grave|baleado|baleada|hospital|internad|uci\b|disparo en|recibio (?:\w+ ){0,3}(?:bala|disparo|impacto))")
MOTOTAXI = re.compile(r"mototaxi")

_VEH = r"(?:bus|buses|omnibus|microbus|combis?|custer|coaster|unidad|unidades|vehiculos?)"
_PER = r"(?:chofer\w*|conductor\w*|cobrador\w*|colectivero\w*|transportista\w*|pasajer\w*)"


def hay_lesion(t):
    """LESION, pero "bus baleado" no es un herido (P-18): en cada "baleado" manda el sustantivo más cercano
    hacia atrás. "Chofer de bus baleado" sí cuenta; "bus lleno de pasajeros fue baleado", no."""
    t = re.sub(r"\b(?:sin (?:dejar |causar |registrar )?|no (?:hubo|dejo|hay|se reportan|se registraron) )(?:personas )?"
               r"(?:herid|victima|lesionad)\w*", " ", t)  # "sin dejar heridos" (P-19)
    t = re.sub(rf"\b(?:llen\w+ de|replet\w+ de|con|recogia) pasajer\w+(?: a bordo)?", " ", t)
    t = re.sub(rf"\b({_PER}) (?:de|del|en) (?:un |una |la |el )?{_VEH}\b", r"\1", t)

    def quitar(m):
        previos = re.findall(rf"\b(?:{_VEH}|{_PER})\b", t[:m.start()])
        return " " if previos and re.fullmatch(_VEH, previos[-1]) else m.group(0)
    # "balean a chofer" (activa) es un herido, igual que "chofer baleado"
    if re.search(r"\blo (?:balean|balearon)\b", t):  # "¡Lo balearon…!": es una persona
        return True
    if re.search(rf"\bbalea\w* a (?:un |una |otro |joven )?{_PER}\b", t) and not re.search(r"\bileso|salv\w+ de morir", t):
        return True
    return bool(LESION.search(re.sub(r"\bbalead[oa]s?\b", quitar, t)))


ROLES = [("cobrador", r"cobrador"), ("chofer", r"chofer|conductor|conductora|transportista"),
         ("pasajero", r"pasajer")]
MUERTE = re.compile(r"(asesin|acribill|matan|mataron|muere|murio|murieron|mueren|muerto|sin vida|fallec|ejecut|"
                    r"pierde la vida|perdio la vida|dan muerte)")
# "intentaron asesinarlo", "sobrevive a atentado": no hubo muerte
NO_MUERTE = re.compile(r"(?:intent\w*|trataron de|quisieron|planeaban)\s+(?:de\s+)?(?:asesin|matar)\w*")
UNIDAD = [("combi", r"combi"), ("cúster", r"custer|coaster"), ("colectivo", r"colectivo"),
          ("mototaxi", r"mototaxi"), ("bus", r"\bbus|omnibus|microbus")]

COMILLAS = r"[\"'‘’“”«»]"
MESES = r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|setiembre|septiembre|octubre|noviembre|diciembre)"
PAT_EMPRESA = [
    re.compile(COMILLAS + r"([^\"'‘’“”«»]{2,40})" + COMILLAS),  # nombre entre comillas
    # "empresa 5 de Junio", "línea 11 de Noviembre": el número es parte del nombre
    re.compile(rf"(?i:empresa|l[ií]nea)\s+(?i:de\s+transportes?\s+)?([0-9]{{1,2}} de (?i:{MESES}))\b"),
    re.compile(r"(?i:empresa) (?i:de transportes? )?(?i:y servicios )?((?:[A-ZÁÉÍÓÚÑ0-9][\wÁÉÍÓÚÑáéíóúñ\.]*\s?){1,4})"),
    re.compile(r"(?:bus|buses|unidad|combi|custer|cúster|chofer|conductor|cobrador) (?:de (?:la )?)?((?:El|La|Los|Las|Línea|Linea)\s[\wÁÉÍÓÚÑáéíóúñ0-9]+(?:\s[A-ZÁÉÍÓÚÑ0-9][\wáéíóúñ]*)?)"),
    re.compile(r"\b((?:línea|linea|ruta)\s+[0-9]{1,4}(?:\s?(?-i:[A-Z]))?(?!\s+de\s)|(?:línea|linea)\s+(?-i:[A-Z]{1,2}))\b", re.I),
    re.compile(r"(?:línea|linea) ((?:El |La |Los |Las )?[A-ZÁÉÍÓÚÑ][\wáéíóúñ]{3,}(?:\s[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)?)"),  # "línea Pesqueros"
    # "bus de Translima", "chofer de Etmosa": una palabra con mayúscula que no sea distrito
    re.compile(r"(?:bus|buses|ómnibus|omnibus|combi|cúster|custer|chofer|conductor|cobrador|unidad) de ([A-ZÁÉÍÓÚÑ][\wáéíóúñ]{3,}(?:\s(?:del?\s)?[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)?)"),
    # "la 91", "de la 10E"; no "la 1 de la madrugada", "pasada la 1:30"
    re.compile(r"(?<!pasada )(?<!eso de )\b(?:la|de la)\s+([0-9]{1,3}(?:\s?[A-Z])?)\b(?!\s*(?::|de la|de |h\b|a\.\s?m|p\.\s?m|am\b|pm\b))"),
]
CONTEXTO_EMPRESA = re.compile(r"(bus|buses|empresa|linea|chofer|conductor|cobrador|combi|custer|"
                              r"unidad|transportes?|ruta|de la|del|de)\s*$")
VACIAS = {"el", "la", "los", "las", "de", "del", "y", "en", "con", "a", "su", "un", "una"}
NO_EMPRESA = re.compile(r"^(lima|callao|el callao|la victoria|los olivos|la molina|la perla|la punta|"
                        r"los mexicanos|el tren de aragua|tren de aragua|los pulpos|los pepes|terror|"
                        r"a plena luz del dia|video|videos|en vivo|urgente|ultimo minuto|"
                        r"pagaba|no pago|cupo|cupos|el|la|callao unido|los injertos|los malditos|"
                        r"los pulpos|la jauria|el monstruo|unidad|perla argentina|la perla argentina)$")


# empresas de buses interprovinciales: no son transporte urbano (D-14); quedan en ataques.csv
# con ambito=interprovincial, pero fuera del mapa y de las propuestas de ruta
INTERPROVINCIAL = {"z buss", "peru bus", "hre express", "el dorado", "civa", "cruz del sur", "oltursa",
                   "movil bus", "flores hermanos", "ittsa", "tepsa"}
INTERPROV = re.compile(r"(interprovincial|agencia de viajes|terminal terrestre)")

# nombres que la prensa escribe de varias formas (clave: sin espacios)
SINONIMOS = {"zbuss": "z buss", "chino": "el chino", "chinos": "el chino", "etuchisa": "el chino",
             "sol": "sol de oro", "flores": "las flores", "rapido": "el rapido",
             "elrapido": "el rapido", "triangulo": "el triangulo", "mandarino": "el mandarino",
             "tigrillo": "el tigrillo", "losrojitos": "rojitos", "cruz": "cruz del centro",
             "triangulito": "el triangulo", "eltriangulito": "el triangulo", "machupicchu": "machu picchu",
             "mandarinos": "el mandarino", "mariscalcastilla": "mariscal ramon castilla",
             "etulasa": "etul4sa", "etul4": "etul4sa", "etupsa73": "etupsa",
             "loschinos": "el chino", "consorcioroma": "roma"}


def limpiar_empresa(s):
    s = s.strip(" .,:;-–—!¡?¿")
    pal = s.split()
    if len(pal) >= 2 and pal[0][:1].isupper() and norm(pal[0]).upper() in NOMBRES_PILA:
        return None  # "conductor de Juan Pérez": es una persona, no una empresa (privacidad)
    if not re.fullmatch(r"(?i)(?:l[ií]nea|ruta)\s+[ay]", s.strip()):  # "línea A" no es "línea" + "a"
        s = re.sub(r"\s+(en|de|y|con|tras|por|que|al|a|frente|cerca)$", "", s.strip(), flags=re.I)
    s = re.sub(r"\s+(en|tras|por|que|frente|cerca)\s.*$", "", s, flags=re.I)
    n = norm(s)
    n = re.sub(r"^(empresa|linea)\s+", lambda m: m.group(0) if m.group(1) == "linea" else "", n)
    n = re.sub(r"\s+(s\.?a\.?c?\.?|sac|sa)$", "", n).strip()
    n = re.sub(r"\.\s+(la|el|los|las)$", "", n)  # "JC. La víctima…" → "jc"
    n = re.sub(r"^(?:(?:la|de la|ruta|linea)\s+)?([0-9]{1,3}) ([a-z])$", r"linea \1\2", n)  # "10 E", "ruta 10 E" → "linea 10e"
    n = re.sub(r"^([a-z]{4,}) linea(?: [a-z0-9]{1,2})?$", r"\1", n)  # "etupsa linea a" → "etupsa"
    n = re.sub(r"^(?:la|de la|ruta|linea)\s+([0-9]{1,4}[a-z]?)$", r"linea \1", n)
    if any(n == a for a, _ in ALIAS):  # "bus Los Olivos" es distrito, no empresa
        return None
    n = re.sub(r"^(?:la|las|los)\s+(?=[a-z]{4,})", "", n) if not n.startswith(("la 5", "la 9")) else n
    if not n or n in VACIAS or NO_EMPRESA.match(n) or any(n == a for a, _ in ALIAS):
        return None
    if re.match(r"^[0-9]{1,4}[a-z]?$", n):
        n = "linea " + n
    n = re.sub(r"^(?:e\.?\s?t\.?|ett|empresa de transportes?)\s+", "", n).strip(" .")
    n = SINONIMOS.get(n.replace(" ", ""), n)
    if n in ("linea", "ruta", "empresa", "transportes") or len(n.replace(" ", "")) < 3:
        return None
    return n


def empresa_de(texto, patrones):
    """Primera empresa que dan los patrones, en orden de prioridad."""
    for i, p in enumerate(patrones):
        for m in p.finditer(texto):
            if i == 0:  # comillas: exigir contexto de transporte justo antes y nombre corto
                antes = norm(texto[max(0, m.start() - 30):m.start()])
                if not CONTEXTO_EMPRESA.search(antes) or len(m.group(1).split()) > 4:
                    continue
            e = limpiar_empresa(m.group(1))
            if e:
                return e
    return ""


def elegir_distrito(t):
    """Prefiere el distrito que sigue a 'en' o abre el titular ('SJM: ...'); si no, el primero."""
    hallados = []
    ocupado = set()
    for a, d in ALIAS:  # largos primero; no contar "miraflores" dentro de "san juan de miraflores"
        for m in re.finditer(rf"\b{re.escape(a)}\b", t):
            if any(i in ocupado for i in range(m.start(), m.end())):
                continue
            ocupado.update(range(m.start(), m.end()))
            if re.search(r"(?:avenida|av\.?|jr\.?|jiron|calle|canta|ovalo|puente|paradero)\s+$", t[max(0, m.start() - 12):m.start()]):
                continue  # "avenida Canta Callao", "Av. Santa Rosa": es una vía, no el distrito
            antes = t[max(0, m.start() - 4):m.start()]
            prioridad = 0 if (m.start() == 0 or antes.endswith(("en ", "el ")) or
                              t[m.end():m.end() + 1] == ":") else 1
            hallados.append((prioridad, m.start(), d))
    return min(hallados)[2] if hallados else ""


def extraer(nota):
    titulo = re.sub(r"\s+-\s+[^-]{2,60}$", "", nota["titulo"])  # quitar " - Medio"
    t = norm(titulo)
    r = dict(fecha=nota["fecha"], medio=nota["medio"], titulo=titulo, url=nota["url"])
    t_no = CONTEXTO.sub(" ", t) if ATAQUE_CLARO.search(t) else t
    r["relevante"] = bool(TRANSPORTE.search(t) and ATAQUE.search(t)
                          and not NO_HECHO.search(t_no) and not ACCIDENTE.search(t)
                          and not FUERA_DE_LIMA.search(VIA_CIUDAD.sub(" ", t)))
    r["distrito"] = elegir_distrito(t)
    r["empresa"] = ("cruz del sur" if "cruz del sur" in t else
                    "santo cristo de pachacamilla" if "pachacamilla" in t else empresa_de(titulo, PAT_EMPRESA))
    t_rol = re.sub(r"(?:falso|falsos) pasajeros?|fing\w+ (?:ser )?pasajeros?|haciendose pasar por pasajeros?|"
                   r"como pasajeros?", " ", t)  # el atacante, no la víctima
    r["roles"] = ";".join(n for n, p in ROLES if re.search(p, t_rol))
    r["muerte"] = bool(MUERTE.search(NO_MUERTE.sub(" ", t)))
    # el Ministerio Público solo cuenta ataques con fallecidos o lesionados
    r["con_victimas"] = bool(r["muerte"] or hay_lesion(t))
    r["unidad"] = next((n for n, p in UNIDAD if re.search(p, t)), "")
    return r


def unir_a_mano(hechos):
    """Une hechos que la agrupación automática dejó separados pero son el mismo ataque (D-18):
    data/manual/hechos_unidos.csv. Cada fila es un hecho (fecha ±1 día y trozo de un titular);
    las filas con el mismo `grupo` se unen, con la fecha y el distrito de `queda_fecha`/`queda_distrito`.
    Un grupo de una sola fila no une nada: solo corrige la fecha o el distrito de ese hecho.
    `queda_muerte` (True/False, opcional) fija si hubo muerte cuando el conteo de notas se equivoca.
    `queda_empresa` (opcional) fija la empresa cuando las notas no coinciden (gana sobre el titular).
    `queda_victimas` (True/False, opcional) fija si hubo víctimas (muertos o heridos) cuando los titulares no lo dicen.
    `queda_roles` (opcional, separados por ";"; "-" = ninguno) fija a quién alcanzó el ataque."""
    arch = pathlib.Path(__file__).resolve().parent.parent / "data" / "manual" / "hechos_unidos.csv"
    if not arch.exists():
        return hechos
    grupos = collections.defaultdict(list)
    for r in csv.DictReader(arch.open(encoding="utf-8")):
        grupos[r["grupo"]].append(r)
    quitar = set()
    for g, filas in grupos.items():
        miembros = []
        for r in filas:
            fr, trozo = dt.date.fromisoformat(r["fecha"]), norm(r["titular_contiene"])
            hits = [i for i, h in enumerate(hechos)
                    if abs((dt.date.fromisoformat(h["fecha"]) - fr).days) <= 1
                    and any(trozo in norm(n["titulo"]) for n in h["_notas"])]
            if len(hits) != 1:
                print(f"  aviso: hechos_unidos {g} {r['fecha']} coincide con {len(hits)} hechos; no se une")
                miembros = []
                break
            miembros.append(hits[0])
        miembros = sorted(set(miembros))
        if not miembros:
            continue
        destino = hechos[miembros[0]]
        for i in miembros[1:]:
            h = hechos[i]
            destino["_notas"].extend(h["_notas"])
            destino["_empresas"].update(h["_empresas"])
            destino["_ultima"] = max(destino["_ultima"], h["_ultima"])
            quitar.add(i)
        final = next((r for r in filas if r["queda_fecha"]), None)
        if final:
            destino["fecha"] = final["queda_fecha"]
            destino["distrito"] = final["queda_distrito"] or destino["distrito"]
            if final.get("queda_muerte"):
                destino["_muerte"] = final["queda_muerte"] == "True"
            if final.get("queda_victimas"):
                destino["_victimas"] = final["queda_victimas"] == "True"
            if final.get("queda_roles"):
                destino["_roles"] = final["queda_roles"].strip("-")
            if final.get("queda_empresa"):
                destino["_empresas"] = collections.Counter({SINONIMOS.get(final["queda_empresa"].replace(" ", ""), final["queda_empresa"]): len(destino["_notas"])})
        else:
            print(f"  aviso: hechos_unidos {g} no tiene queda_fecha; se deja la del primer hecho")
    return [h for i, h in enumerate(hechos) if i not in quitar]


def partir_a_mano(hechos):
    """Saca de un hecho las notas de otro ataque y forma con ellas un hecho aparte (D-21):
    data/manual/hechos_partidos.csv. Cada fila es un corte: el hecho de origen se reconoce como en
    los demás archivos (fecha ±1 día y trozo de un titular); se mueven sus notas con fecha desde
    `mover_desde` y/o cuyo titular contiene alguno de los trozos de `mover_contiene` (separados por " | ").
    El hecho nuevo toma `queda_fecha`, `queda_distrito` y `queda_empresa` si se dan; si no, los de sus notas.
    Va antes de las uniones y descartes, así el hecho nuevo se puede unir a otro o descartar."""
    arch = pathlib.Path(__file__).resolve().parent.parent / "data" / "manual" / "hechos_partidos.csv"
    if not arch.exists():
        return hechos

    def rehacer(h, ns):
        h["_notas"] = ns
        h["_empresas"] = collections.Counter(x["empresa"] for x in ns if x["empresa"])
        h["_ultima"] = max(dt.date.fromisoformat(x["fecha"]) for x in ns)
        h["fecha"] = min(x["fecha"] for x in ns)
        dis = collections.Counter(x["distrito"] for x in ns if x["distrito"])
        if h.get("distrito") not in dis:
            h["distrito"] = dis.most_common(1)[0][0] if dis else ""

    nuevos = []
    for r in csv.DictReader(arch.open(encoding="utf-8")):
        fr, trozo = dt.date.fromisoformat(r["fecha"]), norm(r["titular_contiene"])
        hits = [h for h in hechos
                if abs((dt.date.fromisoformat(h["fecha"]) - fr).days) <= 1
                and any(trozo in norm(n["titulo"]) for n in h["_notas"])]
        if len(hits) != 1:
            print(f"  aviso: hechos_partidos {r['nuevo']} coincide con {len(hits)} hechos; no se parte")
            continue
        h = hits[0]
        trozos = [norm(t) for t in r["mover_contiene"].split(" | ") if t.strip()]
        mover = [n for n in h["_notas"]
                 if (r["mover_desde"] and n["fecha"] >= r["mover_desde"])
                 or any(t in norm(n["titulo"]) for t in trozos)]
        if not mover or len(mover) == len(h["_notas"]):
            print(f"  aviso: hechos_partidos {r['nuevo']} movería {len(mover)} de {len(h['_notas'])} notas; no se parte")
            continue
        rehacer(h, [n for n in h["_notas"] if n not in mover])
        nuevo = dict(distrito="")
        rehacer(nuevo, mover)
        if r["queda_fecha"]:
            nuevo["fecha"] = r["queda_fecha"]
        if r["queda_distrito"]:
            nuevo["distrito"] = r["queda_distrito"]
        if r["queda_empresa"]:
            nuevo["_empresas"] = collections.Counter({r["queda_empresa"]: len(mover)})
        nuevos.append(nuevo)
    return sorted(hechos + nuevos, key=lambda h: h["fecha"])


def clave_empresa(e):
    """'etupsa 73' → 'etupsa'; 'el triangulo' → 'triangulo'; 'linea 47' → 'linea47'."""
    e = SINONIMOS.get(e.replace(" ", ""), e)
    e = re.sub(r"^(?:el|la|los|las)\s+", "", e)
    return e.replace(" ", "") if e.startswith("linea") else re.sub(r"[^a-z]", "", e)


def misma_empresa(a, b):
    """Variantes de la misma empresa en la prensa: igual clave, o una empieza con la otra (≥5 letras),
    o la línea y el nombre comparten códigos de ruta exactos ("línea 47" y "Sol de Oro")."""
    if a == b:
        return True
    ka, kb = clave_empresa(a), clave_empresa(b)
    if ka.startswith("linea") and kb.startswith("linea"):  # "línea 50" no es "línea 505" (P-19)
        return ka == kb
    if ka == kb or (min(len(ka), len(kb)) >= 5 and (ka.startswith(kb) or kb.startswith(ka))):
        return True
    ca, cb = codigos_exactos(a), codigos_exactos(b)
    return bool(ca and cb and ca & cb and (len(ca) <= 3 or len(cb) <= 3))


_IDX = None


def codigos_exactos(e):
    global _IDX
    if _IDX is None:
        sys.path.insert(0, str(pathlib.Path(__file__).parent))
        import lineas
        _IDX = (lineas, lineas.cargar_indice())
    cods, tipo = _IDX[0].buscar(e, _IDX[1])
    return set(cods) if tipo in ("exacto", "oficial") and len(cods) <= 3 else set()


def unir_huerfanos(hechos):
    """Un hecho sin empresa se une al único hecho con empresa del mismo distrito (±1 día y misma
    unidad si ambos la dicen). Pasa cuando la primera nota trae solo la empresa y otra solo el distrito:
    "bus de Machu Picchu" + "Cercado de Lima: balean bus" (revisión 2026-12-07)."""
    def unidad(h):
        return {x["unidad"] for x in h["_notas"] if x["unidad"]}
    quitar = set()
    for i, h in enumerate(hechos):
        if h["_empresas"] or not h["distrito"]:
            continue
        f = dt.date.fromisoformat(h["fecha"])
        cand = [j for j, e in enumerate(hechos)
                if j != i and j not in quitar and e["_empresas"] and e["distrito"] == h["distrito"]
                and abs((dt.date.fromisoformat(e["fecha"]) - f).days) <= 1
                and (not unidad(h) or not unidad(e) or unidad(h) & unidad(e))]
        if len(cand) == 1:
            e = hechos[cand[0]]
            e["_notas"].extend(h["_notas"])
            e["_ultima"] = max(e["_ultima"], h["_ultima"])
            e["fecha"] = min(e["fecha"], h["fecha"])
            quitar.add(i)
    return [h for i, h in enumerate(hechos) if i not in quitar]


def descartar_a_mano(hechos):
    """Quita hechos que, leídas las notas, no son un ataque nuevo al transporte urbano (D-19):
    data/manual/hechos_descartados.csv (fecha ±1 día y trozo de un titular). Quita el hecho entero
    donde está la nota: si el seguimiento quedó agrupado con el ataque, hay que partirlo antes (P-16)."""
    arch = pathlib.Path(__file__).resolve().parent.parent / "data" / "manual" / "hechos_descartados.csv"
    if not arch.exists():
        return hechos
    quitar = set()
    for r in csv.DictReader(arch.open(encoding="utf-8")):
        fr, trozo = dt.date.fromisoformat(r["fecha"]), norm(r["titular_contiene"])
        hits = [i for i, h in enumerate(hechos)
                if abs((dt.date.fromisoformat(h["fecha"]) - fr).days) <= 1
                and any(trozo in norm(n["titulo"]) for n in h["_notas"])]
        if len(hits) != 1:
            print(f"  aviso: hechos_descartados {r['fecha']} coincide con {len(hits)} hechos; no se descarta")
            continue
        n = len(hechos[hits[0]]["_notas"])
        if n >= 6:  # un seguimiento suele ser 1-3 notas; un hecho grande puede ser el ataque mismo (P-16)
            print(f"  aviso: hechos_descartados {r['fecha']} quita un hecho de {n} notas; revisar que no sea el ataque")
        quitar.add(hits[0])
    return [h for i, h in enumerate(hechos) if i not in quitar]


def marcar_blanco(hechos):
    """Marca los ataques cuyo blanco no es una unidad en ruta sino un local, terminal, patio, paradero
    o quien los vigila (D-22): data/manual/hechos_blanco.csv (fecha ±1 día y trozo de un titular).
    Siguen contando en la base; la columna `blanco` (unidad | local) permite separarlos."""
    arch = pathlib.Path(__file__).resolve().parent.parent / "data" / "manual" / "hechos_blanco.csv"
    if not arch.exists():
        return hechos
    for r in csv.DictReader(arch.open(encoding="utf-8")):
        fr, trozo = dt.date.fromisoformat(r["fecha"]), norm(r["titular_contiene"])
        hits = [h for h in hechos
                if abs((dt.date.fromisoformat(h["fecha"]) - fr).days) <= 1
                and any(trozo in norm(n["titulo"]) for n in h["_notas"])]
        if len(hits) != 1:
            print(f"  aviso: hechos_blanco {r['fecha']} coincide con {len(hits)} hechos; no se marca")
            continue
        hits[0]["_blanco"] = r["blanco"]
    return hechos


def agrupar(notas):
    hechos = []
    for n in sorted(notas, key=lambda x: x["fecha"]):
        f = dt.date.fromisoformat(n["fecha"])
        elegido = None
        candidatos = []
        for h in reversed(hechos):
            if (f - h["_ultima"]).days > 3:
                continue  # no "break": la lista no está ordenada por la última nota (revisión 2026-12-07)
            misma = n["empresa"] and any(misma_empresa(n["empresa"], e) for e in h["_empresas"])
            if not n["distrito"] or n["distrito"] != h["distrito"]:
                # otro distrito o sin distrito: solo unir si la empresa coincide
                if not misma:
                    continue
            if n["empresa"] and h["_empresas"] and not misma:
                continue
            # tope desde la primera nota: sin él, notas de días seguidos encadenan ataques distintos
            # (Callao, ago-2026: 4 ataques en 11 días quedaban en un solo hecho; revisión 2026-12-08)
            if (f - dt.date.fromisoformat(h["fecha"])).days > (7 if misma else 4):
                continue
            candidatos.append((0 if misma else 1, abs((f - h["_ultima"]).days), len(candidatos), h))
        elegido = min(candidatos, key=lambda c: c[:3])[3] if candidatos else None
        if elegido is None and not n["distrito"] and not n["empresa"]:
            continue  # no se puede ubicar ni distinguir: suele ser otra nota del mismo hecho
        if elegido is None:
            elegido = dict(fecha=n["fecha"], distrito=n["distrito"], _empresas=collections.Counter(),
                           _ultima=f, _notas=[])
            hechos.append(elegido)
        elegido["_notas"].append(n)
        elegido["_ultima"] = max(elegido["_ultima"], f)
        if n["empresa"]:
            elegido["_empresas"][n["empresa"]] += 1
        if not elegido["distrito"] and n["distrito"]:
            elegido["distrito"] = n["distrito"]
    hechos = marcar_blanco(descartar_a_mano(unir_a_mano(partir_a_mano(unir_huerfanos(hechos)))))
    filas = []
    for i, h in enumerate(hechos, 1):
        ns = h["_notas"]
        unidades = collections.Counter(x["unidad"] for x in ns if x["unidad"])
        roles = collections.Counter(r for x in ns for r in x["roles"].split(";") if r)
        filas.append(dict(
            id=f"A-{i:04d}", fecha=h["fecha"], distrito=h["distrito"],
            empresa=h["_empresas"].most_common(1)[0][0] if h["_empresas"] else "",
            unidad=unidades.most_common(1)[0][0] if unidades else "",
            roles=h.get("_roles", ";".join(r for r, _ in roles.most_common())),
            # mayoría relativa: en hechos de muchas notas, una nota que cita otro crimen no basta
            hubo_muerte=h.get("_muerte", sum(x["muerte"] for x in ns) >= max(1, len(ns) / 4)),
            # si la muerte se fijó a mano en False, solo cuentan las notas con heridos (D-23)
            con_victimas=(h["_victimas"] if "_victimas" in h else
                          any(hay_lesion(norm(x["titulo"])) for x in ns) if h.get("_muerte") is False
                          else any(x["con_victimas"] for x in ns)), n_notas=len(ns),
            blanco=h.get("_blanco", "unidad"),
            titular=max(ns, key=lambda x: len(x["titulo"]))["titulo"],
            urls=" ".join(x["url"] for x in ns),  # todas: ubicar.py y archivar.py las leen; mapa.py muestra 3
            _todas=[x["url"] for x in ns],  # todas las notas (no se escribe): para las correcciones a mano
        ))
        e, t = filas[-1]["empresa"], " ".join(norm(x["titulo"]) for x in ns)
        filas[-1]["ambito"] = "interprovincial" if e in INTERPROVINCIAL or INTERPROV.search(t) else "urbano"
    return filas


LARGO_TEXTO = 800  # solo el inicio de la nota: más abajo suelen citar otros ataques
# El Comercio abre sus textos con este aviso: "Empresa Editora El Comercio" no es una empresa de transporte (P-17)
AVISO_LEGAL = re.compile(r"Entérate de todo.{0,120}?Todos los derechos reservados\s*", re.S)


def empresa_del_texto(filas):
    """Para los hechos sin empresa en el titular, busca la empresa al inicio del texto archivado
    de sus notas (D-17). Se hace después de agrupar, para no cambiar qué notas forman cada hecho.
    Solo los patrones fuertes (comillas con contexto, "empresa X", "línea X", "ruta X"); se queda
    con la empresa más repetida entre las notas del hecho."""
    raiz = pathlib.Path(__file__).resolve().parent.parent
    guid_de_url = {}
    for l in ENTRADA.open(encoding="utf-8"):
        n = json.loads(l)
        guid_de_url[n["url"]] = n["guid"]
    id_de_guid = {}
    archivo = raiz / "data" / "raw" / "archivo.jsonl"
    if archivo.exists():
        for l in archivo.open(encoding="utf-8"):
            e = json.loads(l)
            if e.get("texto") == "ok":
                id_de_guid[e["guid"]] = e["id"]
    faltan = sum(not (raiz / "data" / "raw" / "articulos" / f"{i}.json").exists() for i in id_de_guid.values())
    if faltan:
        print(f"  AVISO: faltan {faltan} textos en data/raw/articulos/ (solo en disco); algunos hechos perderán la empresa")
    nuevas = 0
    for f in filas:
        f["empresa_fuente"] = "titular" if f["empresa"] else ""
        if f["empresa"]:
            continue
        votos = collections.Counter()
        for u in f["_todas"]:
            nid = id_de_guid.get(guid_de_url.get(u))
            arch = raiz / "data" / "raw" / "articulos" / f"{nid}.json"
            if not (nid and arch.exists()):
                continue
            texto = AVISO_LEGAL.sub("", json.loads(arch.read_text(encoding="utf-8"))["texto"])[:LARGO_TEXTO]
            e = empresa_de(texto, PAT_EMPRESA[:6])
            if e:
                votos[e] += 1
        if votos:
            f["empresa"], f["empresa_fuente"] = votos.most_common(1)[0][0], "texto"
            if f["empresa"] in INTERPROVINCIAL:
                f["ambito"] = "interprovincial"
            nuevas += 1
    return nuevas


def revisar_a_mano(filas, titulo_de_url):
    """Rutas asignadas a mano tras leer las notas (D-16): data/manual/rutas_revisadas.csv.
    Cada fila se identifica por fecha (±1 día), distrito y un trozo de un titular del hecho, porque
    los id A-xxxx cambian cuando se reagrupan los hechos. Marca cruce_ruta = "revisado", o
    "propuesta descartada" si la fila no trae código."""
    arch = pathlib.Path(__file__).resolve().parent.parent / "data" / "manual" / "rutas_revisadas.csv"
    if not arch.exists():
        return
    for r in csv.DictReader(arch.open(encoding="utf-8")):
        fr = dt.date.fromisoformat(r["fecha"])
        trozo = norm(r["titular_contiene"])
        hits = [f for f in filas
                if abs((dt.date.fromisoformat(f["fecha"]) - fr).days) <= 1
                and norm(f["distrito"]) == norm(r["distrito"])
                and any(trozo in norm(titulo_de_url.get(u, "")) for u in f["_todas"])]
        if len(hits) != 1:
            print(f"  aviso: revisión manual {r['fecha']} {r['distrito']} coincide con {len(hits)} hechos; no se aplica")
            continue
        f = hits[0]
        # sin código: la propuesta automática se revisó y no se sostiene (no se vuelve a proponer)
        if r["codigos_ruta"]:
            f["codigos_ruta"], f["cruce_ruta"] = r["codigos_ruta"], "revisado"
        elif not f["codigos_ruta"]:
            f["cruce_ruta"] = "propuesta descartada"
        if r["empresa"] and f.get("empresa_fuente") != "titular":
            f["empresa"], f["empresa_fuente"] = r["empresa"], "a mano"


def main():
    notas = [json.loads(l) for l in ENTRADA.open(encoding="utf-8")]
    # mismo titular en varias consultas → una sola nota
    unicas = {}
    for n in notas:
        unicas.setdefault((n["fecha"], norm(n["titulo"])), n)
    ext = [extraer(n) for n in unicas.values()]
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with SALIDA_NOTAS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ext[0]))
        w.writeheader()
        w.writerows(sorted(ext, key=lambda x: x["fecha"]))
    rel = [e for e in ext if e["relevante"]]
    filas = agrupar(rel)
    # código de ruta ATU según el directorio de líneas (scripts/lineas.py)
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import lineas
    n_texto = empresa_del_texto(filas)
    idx = lineas.cargar_indice()
    for f in filas:
        cods, tipo = lineas.buscar(f["empresa"], idx) if f["empresa"] else ([], "")
        f["codigos_ruta"] = " ".join(cods)
        f["cruce_ruta"] = tipo
    revisar_a_mano(filas, {e["url"]: e["titulo"] for e in ext})
    for f in filas:
        f.pop("_todas", None)
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    con_emp = sum(1 for x in filas if x["empresa"])
    con_dis = sum(1 for x in filas if x["distrito"])
    print(f"notas: {len(notas)} ({len(unicas)} únicas), relevantes: {len(rel)}")
    print(f"empresa sacada del texto archivado (no del titular): {n_texto} hechos")
    print(f"hechos: {len(filas)}; con empresa {con_emp} ({con_emp/len(filas):.0%}), "
          f"con distrito {con_dis} ({con_dis/len(filas):.0%})")


if __name__ == "__main__":
    main()
