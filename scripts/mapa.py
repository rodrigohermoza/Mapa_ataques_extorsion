"""Mapa de ataques y rutas → results/mapa.html.

La página lleva los datos dentro, salvo los recorridos de las rutas (2.3 MB), que van en results/rutas.js y se
cargan solo al mirar las líneas. El diseño está en scripts/mapa_plantilla.html (D-26). Al verla carga Leaflet
1.9.4 (unpkg, con verificación de integridad) y el mapa base de OpenStreetMap en gris.
Se publica en GitHub Pages (.github/workflows/pages.yml).

Orden de la página: qué pasa (cifras y buscador), si va en aumento, dónde, lista de ataques y cómo se sabe.
Cada distrito, línea y empresa tiene su ficha con dirección propia (#distrito-…, #ruta-…, #empresa-…).
No se muestran titulares (pueden nombrar a víctimas).

Solo Python estándar: python3 -I scripts/mapa.py
"""
import csv
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ubicar import ALIAS, norm  # noqa: E402  (misma clave de distrito que distritos_lima.geojson)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
P = RAIZ / "data" / "processed"
PLANTILLA = pathlib.Path(__file__).parent / "mapa_plantilla.html"
SALIDA = RAIZ / "results" / "mapa.html"
TRAZADOS = RAIZ / "results" / "rutas.js"
MEDIOS = {"tvperu.gob.pe": "TV Perú", "TVPerú": "TV Perú", "Trome.com": "Trome", "www.apnoticias.pe": "AP Noticias"}  # el mismo medio con dos nombres
CAMPOS = ("estado", "empresa", "ruc", "apodos", "tipo_ruta", "carroceria", "flota_requerida",
          "km_trazado", "distrito_inicio", "distrito_fin")


def leer(nombre):
    with (P / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def enlaces_reales():
    """Por URL de Google Noticias: enlace real del medio (si ya se archivó), medio y fecha de la copia en
    Internet Archive (AAAAMMDDhhmmss)."""
    guid, medio, copia = {}, {}, {}
    for l in (RAIZ / "data" / "raw" / "noticias.jsonl").open(encoding="utf-8"):
        n = json.loads(l)
        guid[n["guid"]] = n["url"]
        medio[n["url"]] = MEDIOS.get(n["medio"], n["medio"])
    real = {}
    archivo = RAIZ / "data" / "raw" / "archivo.jsonl"
    if archivo.exists():
        for l in archivo.open(encoding="utf-8"):
            e = json.loads(l)
            if e.get("url_real") and e["guid"] in guid:
                u = guid[e["guid"]]
                real[u] = sin_texto_facebook(e["url_real"])
                m = re.search(r"/web/(\d{14})", e.get("wayback") or "")
                if m and "facebook.com" not in real[u]:  # la dirección de la copia repetiría el texto del post
                    copia[u] = m.group(1)
    return real, medio, copia


def elegir_enlaces(urls, real, medio, copia, n=3):
    """Hasta n notas de medios distintos: primero las que tienen copia o enlace real; Facebook al final."""
    orden = sorted(urls, key=lambda u: (medio.get(u) == "Facebook", u not in copia, u not in real))
    por_medio = {}
    for u in orden:
        por_medio.setdefault(medio.get(u, u), u)
    return list(por_medio.values())[:n]


def sin_texto_facebook(u):
    """Facebook pone el inicio del post en la URL, a veces con el nombre de la víctima:
    .../posts/-un-suboficial-...-identificado-como-.../163858.../ → .../posts/163858.../ (abre igual)."""
    return re.sub(r"(facebook\.com/[^/]+/(?:posts|photos|videos))/[^/]*-[^/]*/(\d+)", r"\1/\2", u)


def main():
    geo = json.loads((P / "rutas_trazados.geojson").read_text(encoding="utf-8"))
    rutas = {}
    for r in leer("ataques_por_ruta.csv"):
        d = {k: r[k] for k in CAMPOS}
        rutas[r["ruta"]] = d
    lineas = {}
    for f in geo["features"]:
        lineas.setdefault(f["properties"]["ruta"], []).extend(f["geometry"]["coordinates"])

    real, medio, copia = enlaces_reales()
    propuestas = {}  # D-13: rutas propuestas para ataques sin código (no cuentan en el reparto)
    if (P / "rutas_propuestas.csv").exists():
        propuestas = {r["id"]: (r["rutas_propuestas"].split(), r["confianza"])
                      for r in leer("rutas_propuestas.csv") if r["rutas_propuestas"]}
    hechos = {a["id"]: a for a in leer("ataques.csv")}
    ataques = []
    for a in leer("ataques_ubicados.csv"):
        if a.get("ambito") == "interprovincial":
            continue  # D-14: el mapa es del transporte urbano
        todas = a["urls"].split()
        urls = elegir_enlaces(todas, real, medio, copia)
        ataques.append({
            "f": a["fecha"], "d": a["distrito"], "p": a["precision"],
            "k": ALIAS.get(norm(a["distrito"]), norm(a["distrito"])) if a["distrito"] else "",
            "lat": float(a["lat"]) if a["lat"] else None, "lon": float(a["lon"]) if a["lon"] else None,
            "l": a["lugar"], "c": [c for c in a["codigos_ruta"].split() if c in rutas],
            "m": a["hubo_muerte"] == "True", "r": a["roles"].replace(";", ", "), "e": a["empresa"],
            "t": hechos[a["id"]]["unidad"], "nm": len({medio.get(u, u) for u in todas}),  # medios distintos que lo publicaron
            "u": [real.get(u, u) for u in urls], "n": [medio.get(u, "") for u in urls],
            "w": [copia.get(u, "") for u in urls]})
        if a.get("blanco") == "local":  # D-22: local, terminal, patio, paradero o su vigilancia
            ataques[-1]["b"] = 1
        if a["id"] in propuestas:
            ataques[-1]["pr"], ataques[-1]["pc"] = propuestas[a["id"]]
    ataques.sort(key=lambda a: a["f"])
    distritos = json.loads((P / "distritos_lima.geojson").read_text(encoding="utf-8"))
    nombres = {}  # el nombre con tildes que usa la prensa ("Rímac", no "Rimac")
    for a in ataques:
        if a["k"]:
            nombres.setdefault(a["k"], a["d"])
    for f in distritos["features"]:
        f["properties"]["distrito"] = nombres.get(f["properties"]["clave"], f["properties"]["distrito"])
    # Los canales directos no cuentan: solo cubren cinco medios y las últimas horas (D-27).
    # "va hasta el N" y los meses completos dependen de la última nota bajada, no del día en que se genera
    with (RAIZ / "data" / "raw" / "noticias.jsonl").open(encoding="utf-8") as f:
        notas = [(n["fecha"], n["consulta"].startswith("directo")) for n in map(json.loads, f)]
    hasta = max(fecha for fecha, directa in notas if not directa)
    canales = max(fecha for fecha, _ in notas)  # hasta dónde llegan los canales directos
    # los que se pueden poner al lado del boletín del Ministerio Público (validar.py), sin interprovinciales
    comparables = sum(a["con_victimas"] == "True" and a["ambito"] == "urbano" and "2024-08" <= a["fecha"][:7] <= "2026-05"
                      for a in hechos.values())
    meta = dict(generado=datetime.date.today().isoformat(), hasta=hasta, canales=canales)
    datos = json.dumps({"rutas": rutas, "ataques": ataques, "distritos": distritos, "meta": meta},
                       ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    SALIDA.write_text(PLANTILLA.read_text(encoding="utf-8").replace("__COMPARABLES__", str(comparables))
                      .replace("__DATOS__", datos), encoding="utf-8")
    TRAZADOS.write_text("window.TRAZADOS=" + json.dumps(lineas, separators=(",", ":")) + ";\n", encoding="utf-8")
    con = {k: sum(a["p"] == k for a in ataques) for k in ("lugar", "distrito")}
    print(f"{len(ataques)} ataques ({con['lugar']} con lugar, {con['distrito']} por distrito) → "
          f"{SALIDA.relative_to(RAIZ)} ({SALIDA.stat().st_size / 1e6:.1f} MB) y {TRAZADOS.name} ({TRAZADOS.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
