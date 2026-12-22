"""Ubica cada ataque en el mapa → data/processed/ataques_ubicados.csv y distritos_lima.geojson.

Dos niveles de precisión (D-12):
  "lugar"     se encontró una vía o lugar (avenida, jirón, paradero, óvalo…) en el titular o en el
              texto archivado de la nota, Nominatim (OpenStreetMap) lo ubicó y el punto cae DENTRO del
              distrito del ataque. Si el ataque tiene rutas candidatas, además debe quedar a ≤1 km de una
              de ellas. Sin distrito, se acepta solo a ≤500 m de una ruta candidata. Para una avenida, el
              punto es un tramo de ella dentro del distrito: aproximado (error de hasta ~1-2 km).
  "distrito"  solo se sabe el distrito: el punto es el centro del distrito (en el mapa va como círculo
              agregado, nunca como punto exacto).
  ""          sin distrito ni lugar: no se dibuja.

Nominatim: gratis, máximo 1 consulta por segundo (se usa 1.1 s), sin datos personales (solo el lugar y
el distrito). Las respuestas se guardan en data/processed/geocache.json: cada consulta se hace una sola
vez y las corridas siguientes solo preguntan lo nuevo. --sin-red usa solo la caché.

Límites distritales: data/raw/limites/peru_distrital_simple.geojson (github.com/juaneladio/peru-geojson,
MPL-2.0). Solo Python estándar + curl: python3 -I scripts/ubicar.py
"""
import csv
import json
import math
import pathlib
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
P = RAIZ / "data" / "processed"
LIMITES = RAIZ / "data" / "raw" / "limites" / "peru_distrital_simple.geojson"
CACHE = P / "geocache.json"
UA = "mapa-crimen/0.1 (proyecto de datos abiertos; uso bajo)"
PAUSA = 1.1
MAX_CONSULTAS = 400
MAX_DIST_RUTA = 1000  # m: un lugar más lejos de todas sus rutas candidatas se descarta  # tope por corrida, por cortesía con el servicio
# centro aproximado (lon, lat) de los distritos sin polígono en la fuente (P-11): Nominatim no los
# devuelve como distrito ("Distrito de Santa Anita" → sin resultado), así que quedaban fuera del mapa.
# Puntos tomados a ojo del mapa de OpenStreetMap (municipalidad / centro urbano), ±500 m.
CENTROS_FIJOS = {"SANTA ANITA": (-76.9715, -12.0447), "LA PUNTA": (-77.1631, -12.0726)}
LIMA_VIEWBOX = "-77.25,-11.55,-76.60,-12.55"  # lon1,lat1,lon2,lat2
ALIAS = {"CERCADO DE LIMA": "LIMA", "LURIGANCHO-CHOSICA": "LURIGANCHO", "PUEBLO LIBRE": "MAGDALENA VIEJA",
         "CARMEN DE LA LEGUA": "CARMEN DE LA LEGUA REYNOSO"}
NOMBRE_MAPA = {"MAGDALENA VIEJA": "Pueblo Libre", "LIMA": "Cercado de Lima", "LURIGANCHO": "Lurigancho-Chosica"}

TIPO = (r"(?i:avenida|av\.|jir[oó]n|jr\.|calle|carretera|autopista|v[ií]a expresa|[oó]valo|puente|paradero|"
        r"pasaje|prolongaci[oó]n|alameda|malec[oó]n|plaza|mercado|urbanizaci[oó]n|urb\.|"
        r"asentamiento humano|aa\.?\s?hh\.?|cooperativa|parque|panamericana(?: norte| sur)?|"
        r"carretera central|ramiro pr[ií]al[eé])")
# el nombre empieza con mayúscula o número (sin re.I: así no se cuela "en medio de…")
# "Antonio de Zela", "Dos de Mayo": los conectores también valen dentro del nombre.
# \ufffd entra en la palabra para poder descartar textos mal decodificados ("Los H\ufffdroes").
_CON = r"(?:(?:de|del|la|las|los|el|y)\s+)*"
_PAL = r"[A-ZÁÉÍÓÚÑ0-9][\wÁÉÍÓÚÑáéíóúñ'’\ufffd-]*\.?"
_CON_DENTRO = r"(?:(?:de|del|la|las|los|el)\s+)*"  # sin "y": "Plaza Dos de Mayo y el Callao" son dos lugares
NOMBRE = rf"({_CON}{_PAL}(?:(?:\s+|(?<=\.)){_CON_DENTRO}{_PAL}){{0,4}})"
LUGAR = re.compile(rf"\b({TIPO})\s+{NOMBRE}")
# vías de muchos km: decir solo "en la Panamericana" no ubica el ataque
SIN_NOMBRE = {"panamericana", "panamericana norte", "panamericana sur", "carretera central", "ramiro prialé",
              "ramiro priale", "vía expresa", "via expresa"}
# Nominatim solo conoce una vía homónima en otra zona del distrito (la del Callao centro, con Miró Quesada, no sale)
HOMONIMOS = {("CALLAO", "AVENIDA 2 DE MAYO"), ("CALLAO", "AVENIDA DOS DE MAYO")}
NO_LUGAR = {"PUENTE PIEDRA", "SJL", "VES", "SMP", "LIMA", "CALLAO"}


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().strip()


# ---------- geometría ----------
def anillos(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return geom["coordinates"]  # MultiPolygon


def dentro(lon, lat, geom):
    for poly in anillos(geom):
        ext, *huecos = poly
        if _en_anillo(lon, lat, ext) and not any(_en_anillo(lon, lat, h) for h in huecos):
            return True
    return False


def _en_anillo(x, y, r):
    c = False
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def centro(geom):
    """Centroide del polígono más grande; si cae fuera (forma rara), el vértice medio."""
    mejor, area_max = None, 0
    for poly in anillos(geom):
        r = poly[0]
        a = cx = cy = 0
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            k = x1 * y2 - x2 * y1
            a += k
            cx += (x1 + x2) * k
            cy += (y1 + y2) * k
        if abs(a) > area_max:
            area_max, mejor = abs(a), (cx / (3 * a), cy / (3 * a), r)
    x, y, r = mejor
    if not dentro(x, y, geom):
        x, y = r[len(r) // 2]
    return round(x, 5), round(y, 5)


def dist_m(lon1, lat1, lon2, lat2):
    kx = 111320 * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot((lon1 - lon2) * kx, (lat1 - lat2) * 110540)


def dist_a_ruta(lon, lat, lineas):
    mejor = float("inf")
    kx = 111320 * math.cos(math.radians(lat))
    for l in lineas:
        for (x1, y1), (x2, y2) in zip(l, l[1:]):
            ax, ay = (x1 - lon) * kx, (y1 - lat) * 110540
            bx, by = (x2 - lon) * kx, (y2 - lat) * 110540
            dx, dy = bx - ax, by - ay
            t = 0 if dx == dy == 0 else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
            mejor = min(mejor, math.hypot(ax + t * dx, ay + t * dy))
    return mejor


def rutas_por_distrito(rutas):
    """{distrito normalizado: rutas cuyo trazado entra en él}. rutas = {código: [líneas]}.
    Solo distritos de Lima y Callao con polígono (Santa Anita y La Punta no tienen, P-11)."""
    geo = json.loads(LIMITES.read_text(encoding="utf-8"))
    polis = {norm(f["properties"]["NOMBDIST"]): f["geometry"] for f in geo["features"]
             if f["properties"]["NOMBPROV"] in ("LIMA", "CALLAO") and f["geometry"]}
    cajas = {}
    for k, g in polis.items():
        xs = [x for poly in anillos(g) for x, _ in poly[0]]
        ys = [y for poly in anillos(g) for _, y in poly[0]]
        cajas[k] = (min(xs), min(ys), max(xs), max(ys))
    out = {k: set() for k in polis}
    for cod, lineas in rutas.items():
        for linea in lineas:
            for x, y in linea[::3]:  # cada 3 vértices basta (trazado simplificado a ~5 m)
                for k, (x1, y1, x2, y2) in cajas.items():
                    if cod not in out[k] and x1 <= x <= x2 and y1 <= y <= y2 and dentro(x, y, polis[k]):
                        out[k].add(cod)
    return out


# ---------- textos ----------
# nombres de pila frecuentes: si aparecen después del inicio del nombre del lugar, lo que sigue suele
# ser una persona ("Avenida Los Rosales Juan Pérez, chofer…"); no debe ir a Nominatim ni al mapa
NOMBRES_PILA = set("""JUAN JOSE LUIS CARLOS JORGE MIGUEL PEDRO MANUEL JESUS VICTOR CESAR ANGEL DAVID JULIO
RAUL MARIO MARCO ANTONIO OSCAR ALEX ALEXANDER EDWIN ELMER WILSON JHON JOHN JHONNY KEVIN BRYAN BRAYAN ANTHONY CRISTIAN
CHRISTIAN DIEGO DANIEL FERNANDO RICARDO ROBERTO WALTER HUGO HECTOR FRANK FREDDY RONALD JIMMY ENRIQUE
MARIA ROSA ANA CARMEN LUZ ROCIO JULIA ELIZABETH KATHERINE MILAGROS YESENIA SANDRA PATRICIA GLORIA""".split())


def cortar_persona(nombre):
    toks = nombre.split()
    for i, t in enumerate(toks[2:], 2):  # "José Carlos Mariátegui", "Víctor Raúl Haya…" son vías
        if (norm(t) in NOMBRES_PILA and norm(toks[i - 1]) not in NOMBRES_PILA
                and i + 1 < len(toks) and toks[i + 1][:1].isupper()):
            return " ".join(toks[:i])
    return nombre


def lugares(texto):
    """Vías o lugares nombrados en el texto, en orden de aparición, sin repetir."""
    vistos, out = set(), []
    for m in LUGAR.finditer(texto):
        tipo, nombre = m.group(1).strip(), m.group(2)
        nombre = re.split(r"\.\s|\.(?=[A-ZÁÉÍÓÚÑ][a-záéíóúñ])", nombre)[0].strip(" .,'’")  # punto seguido (también "Izaguirre.Al")
        if "\ufffd" in nombre:
            continue  # texto archivado con codificación rota
        nombre = cortar_persona(nombre)
        nombre = re.sub(r"\s+(?:de|del|la|las|los|el|y)$", "", nombre)
        tipo_l = tipo.lower()
        if tipo_l in SIN_NOMBRE or norm(f"{tipo} {nombre}") in {norm(x) for x in SIN_NOMBRE} | NO_LUGAR or norm(nombre) in NO_LUGAR:
            continue
        if len(nombre) < 3 or nombre.isdigit():
            continue
        if any(norm(nombre).startswith(x) for x in ("SAN JUAN DE", "VILLA EL", "VILLA MARIA")):
            continue  # es un distrito, no un lugar
        tipo_n = {"av.": "Avenida", "jr.": "Jirón", "urb.": "Urbanización"}.get(tipo_l, tipo.capitalize())
        lugar = f"{tipo_n} {nombre}"
        clave = norm(lugar)
        if clave not in vistos:
            vistos.add(clave)
            out.append(lugar)
    return out


def textos_por_ataque():
    """Para cada URL de Google Noticias: título + inicio del texto archivado (si lo hay)."""
    guid_de_url, titulo = {}, {}
    for l in (RAIZ / "data" / "raw" / "noticias.jsonl").open(encoding="utf-8"):
        n = json.loads(l)
        guid_de_url[n["url"]] = n["guid"]
        titulo[n["url"]] = n["titulo"]
    id_de_guid = {}
    archivo = RAIZ / "data" / "raw" / "archivo.jsonl"
    if archivo.exists():
        for l in archivo.open(encoding="utf-8"):
            e = json.loads(l)
            if e.get("texto") == "ok":
                id_de_guid[e["guid"]] = e["id"]

    def textos(urls):
        out, con_texto = [], 0
        for u in urls:
            out.append(titulo.get(u, ""))
            nid = id_de_guid.get(guid_de_url.get(u))
            f = RAIZ / "data" / "raw" / "articulos" / f"{nid}.json"
            if nid and f.exists():
                out.append(json.loads(f.read_text(encoding="utf-8"))["texto"][:1500])  # el lugar suele ir al inicio
                con_texto += 1
        return out, con_texto
    return textos


# ---------- Nominatim ----------
_COMUNES = set("DE DEL LA LAS LOS EL Y AVENIDA JIRON CALLE OVALO PARADERO PUENTE PLAZA URBANIZACION MERCADO".split())
_NUMEROS = {"UNO": "1", "DOS": "2", "TRES": "3", "CINCO": "5", "OCHO": "8", "NUEVE": "9"}


def mismo_lugar(pedido, devuelto):
    """Nominatim a veces devuelve otra vía que comparte una palabra ("José Gá…" → "Malecón José Olaya", P-18).
    Si comparte solo una parte del nombre, no es la misma. Si no comparte nada, es un nombre alternativo de
    OpenStreetMap ("Pista Nueva" → "Defensores de Lima") y vale."""
    pals = lambda s: {_NUMEROS.get(w, w) for w in re.findall(r"[A-Z0-9]+", norm(s))} - _COMUNES
    a, b = pals(pedido), pals(devuelto.split(",")[0])
    return a <= b or not a & b


def guardar_cache(cache):
    tmp = CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    tmp.replace(CACHE)


def geocodificar(consulta, cache, estado):
    if consulta in cache:
        return cache[consulta]
    if estado["sin_red"] or estado["consultas"] >= MAX_CONSULTAS:
        return None
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": consulta, "format": "jsonv2", "limit": 3, "countrycodes": "pe",
         "viewbox": LIMA_VIEWBOX, "bounded": 1})
    time.sleep(PAUSA)
    estado["consultas"] += 1
    r = subprocess.run(["curl", "-s", "-m", "20", "-A", UA, url], capture_output=True, text=True)
    try:
        res = [{"lat": float(x["lat"]), "lon": float(x["lon"]), "nombre": x.get("display_name", "")[:120]}
               for x in json.loads(r.stdout)]
    except (ValueError, KeyError, TypeError):
        # error de red o límite: no se guarda, se reintenta en otra corrida
        estado["fallos"] = estado.get("fallos", 0) + 1
        if estado["fallos"] >= 3:
            estado["sin_red"] = True
            print("  AVISO: Nominatim falló 3 veces seguidas; el resto de lugares nuevos queda para otra corrida")
        return None
    estado["fallos"] = 0
    cache[consulta] = res
    if estado["consultas"] % 10 == 0:
        guardar_cache(cache)  # si se corta la corrida, no se repiten las consultas
    return res


def main():
    estado = {"sin_red": "--sin-red" in sys.argv, "consultas": 0}
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    geo = json.loads(LIMITES.read_text(encoding="utf-8"))
    distritos = {norm(f["properties"]["NOMBDIST"]): f for f in geo["features"]
                 if f["properties"]["NOMBPROV"] in ("LIMA", "CALLAO")}
    centros = {}
    for k, f in distritos.items():
        if f["geometry"]:
            centros[k] = centro(f["geometry"])
        elif k in CENTROS_FIJOS:  # La Punta y Santa Anita vienen sin polígono en la fuente (P-11)
            centros[k] = CENTROS_FIJOS[k]
        else:
            res = geocodificar(f"Distrito de {f['properties']['NOMBDIST'].title()}, Lima, Perú", cache, estado) or []
            if res:
                centros[k] = (round(res[0]["lon"], 5), round(res[0]["lat"], 5))

    def en_distrito(lon, lat, k):
        g = distritos[k]["geometry"]
        if g:
            return dentro(lon, lat, g)
        return k in centros and dist_m(lon, lat, *centros[k]) <= 3000
    rutas = {}
    for f in json.loads((P / "rutas_trazados.geojson").read_text(encoding="utf-8"))["features"]:
        rutas.setdefault(f["properties"]["ruta"], []).extend(f["geometry"]["coordinates"])
    textos = textos_por_ataque()

    filas, n_texto = [], 0
    for a in csv.DictReader((P / "ataques.csv").open(encoding="utf-8")):
        d = norm(a["distrito"])
        d = ALIAS.get(d, d)
        fila = {"id": a["id"], "fecha": a["fecha"], "distrito": a["distrito"], "lat": "", "lon": "",
                "precision": "", "lugar": "", "dist_ruta_m": "", "codigos_ruta": a["codigos_ruta"],
                "empresa": a["empresa"], "roles": a["roles"], "hubo_muerte": a["hubo_muerte"],
                "n_notas": a["n_notas"], "urls": a["urls"], "ambito": a.get("ambito", "urbano"),
                "blanco": a.get("blanco", "unidad")}
        ts, con_texto = textos(a["urls"].split())
        n_texto += con_texto > 0
        if d in centros:
            fila["lon"], fila["lat"] = centros[d]
            fila["precision"] = "distrito"
            nom_d = NOMBRE_MAPA.get(d, a["distrito"])
            for lugar in lugares(" \n".join(ts))[:4]:
                resto = re.sub(r"^(?:de|del)\s+", "", lugar.split(" ", 1)[1]) if " de" in lugar else ""
                if ALIAS.get(norm(resto), norm(resto)) in distritos or norm(resto) in NO_LUGAR \
                        or (d, norm(lugar)) in HOMONIMOS:
                    continue  # "paradero de Comas" no dice dónde: es solo el distrito
                res = geocodificar(f"{lugar}, {nom_d}, Lima, Perú", cache, estado) or []
                ok = [r for r in res if en_distrito(r["lon"], r["lat"], d) and mismo_lugar(lugar, r["nombre"])]
                cods = [c for c in a["codigos_ruta"].split() if c in rutas]
                elegido = None
                for r in ok:
                    dm = min(dist_a_ruta(r["lon"], r["lat"], rutas[c]) for c in cods) if cods else None
                    if dm is None or dm <= MAX_DIST_RUTA:  # con ruta: el lugar debe quedar cerca de ella
                        elegido = (r, dm)
                        break
                if elegido:
                    r, dm = elegido
                    fila.update(lat=round(r["lat"], 5), lon=round(r["lon"], 5), precision="lugar", lugar=lugar,
                                dist_ruta_m="" if dm is None else round(dm))
                    break
        elif a["codigos_ruta"].strip():
            # sin distrito: se acepta el lugar solo si cae a ≤500 m de una de sus rutas candidatas
            cods = [c for c in a["codigos_ruta"].split() if c in rutas]
            for lugar in lugares(" \n".join(ts))[:4] if cods else []:
                res = geocodificar(f"{lugar}, Lima, Perú", cache, estado) or []
                for r in (r for r in res if mismo_lugar(lugar, r["nombre"])):
                    dm = min(dist_a_ruta(r["lon"], r["lat"], rutas[c]) for c in cods)
                    if dm <= 500:  # más estricto: sin distrito no hay otro control
                        fila.update(lat=round(r["lat"], 5), lon=round(r["lon"], 5), precision="lugar",
                                    lugar=lugar, dist_ruta_m=round(dm))
                        break
                if fila["precision"]:
                    break
        filas.append(fila)

    guardar_cache(cache)
    with (P / "ataques_ubicados.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    def titulo(t):  # "SAN JUAN DE LURIGANCHO" → "San Juan de Lurigancho"
        return " ".join(w.lower() if i and w.lower() in ("de", "del", "la", "las", "los") else w.capitalize()
                        for i, w in enumerate(t.split()))
    feats = [{"type": "Feature", "properties": {"distrito": NOMBRE_MAPA.get(k, titulo(f["properties"]["NOMBDIST"])),
                                                "clave": k, "centro": centros[k]},
              "geometry": f["geometry"]} for k, f in sorted(distritos.items()) if k in centros]
    (P / "distritos_lima.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                                         ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    prec = {k: sum(f["precision"] == k for f in filas) for k in ("lugar", "distrito", "")}
    cerca = sum(1 for f in filas if f["dist_ruta_m"] != "" and f["dist_ruta_m"] <= 500)
    con_ruta = sum(1 for f in filas if f["dist_ruta_m"] != "")
    print(f"{len(filas)} ataques: {prec['lugar']} con lugar, {prec['distrito']} solo distrito, "
          f"{prec['']} sin ubicar; {n_texto} con texto archivado; {estado['consultas']} consultas nuevas a "
          f"Nominatim; lugar a ≤500 m de su ruta: {cerca} de {con_ruta}")


if __name__ == "__main__":
    main()
