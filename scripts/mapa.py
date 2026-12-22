"""Mapa de ataques y rutas → results/mapa.html.

Un solo HTML con los datos dentro; el diseño está en scripts/mapa_plantilla.html (D-25). Al verlo carga
Leaflet 1.9.4 (unpkg, con verificación de integridad) y el mapa base de OpenStreetMap en gris.
Se publica en GitHub Pages (.github/workflows/pages.yml).

El mapa muestra una sola cosa a la vez, según la pestaña:
  - Distritos: color según los ataques del periodo, y puntos en los lugares conocidos (D-12).
  - Rutas y Empresas: rutas de la ATU coloreadas por sus ataques (reparto 1/n, D-10).
  - Evolución: cambio por distrito entre los dos últimos años, en los mismos meses (D-15).
Al elegir un distrito, ruta, empresa o punto, el panel muestra sus ataques con enlaces a las noticias.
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
CAMPOS = ("estado", "empresa", "ruc", "apodos", "tipo_ruta", "carroceria", "flota_requerida",
          "km_trazado", "distrito_inicio", "distrito_fin")


def leer(nombre):
    with (P / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def enlaces_reales():
    """({URL de Google Noticias: enlace real del medio, si ya se archivó}, {URL de Google Noticias: medio})."""
    guid, medio = {}, {}
    for l in (RAIZ / "data" / "raw" / "noticias.jsonl").open(encoding="utf-8"):
        n = json.loads(l)
        guid[n["guid"]] = n["url"]
        medio[n["url"]] = n["medio"]
    real = {}
    archivo = RAIZ / "data" / "raw" / "archivo.jsonl"
    if archivo.exists():
        for l in archivo.open(encoding="utf-8"):
            e = json.loads(l)
            if e.get("url_real") and e["guid"] in guid:
                real[guid[e["guid"]]] = sin_texto_facebook(e["url_real"])
    return real, medio


def sin_texto_facebook(u):
    """Facebook pone el inicio del post en la URL, a veces con el nombre de la víctima:
    .../posts/-un-suboficial-...-identificado-como-.../163858.../ → .../posts/163858.../ (abre igual)."""
    return re.sub(r"(facebook\.com/[^/]+/(?:posts|photos|videos))/[^/]*-[^/]*/(\d+)", r"\1/\2", u)


def main():
    geo = json.loads((P / "rutas_trazados.geojson").read_text(encoding="utf-8"))
    rutas = {}
    for r in leer("ataques_por_ruta.csv"):
        d = {k: r[k] for k in CAMPOS}
        d["lineas"] = []
        rutas[r["ruta"]] = d
    for f in geo["features"]:
        rutas[f["properties"]["ruta"]]["lineas"] += f["geometry"]["coordinates"]

    real, medio = enlaces_reales()
    propuestas = {}  # D-13: rutas propuestas para ataques sin código (no cuentan en el reparto)
    if (P / "rutas_propuestas.csv").exists():
        propuestas = {r["id"]: (r["rutas_propuestas"].split(), r["confianza"])
                      for r in leer("rutas_propuestas.csv") if r["rutas_propuestas"]}
    ataques = []
    for a in leer("ataques_ubicados.csv"):
        if a.get("ambito") == "interprovincial":
            continue  # D-14: el mapa es del transporte urbano
        urls = a["urls"].split()
        ataques.append({
            "f": a["fecha"], "d": a["distrito"], "p": a["precision"],
            "k": ALIAS.get(norm(a["distrito"]), norm(a["distrito"])) if a["distrito"] else "",
            "lat": float(a["lat"]) if a["lat"] else None, "lon": float(a["lon"]) if a["lon"] else None,
            "l": a["lugar"], "c": [c for c in a["codigos_ruta"].split() if c in rutas],
            "m": a["hubo_muerte"] == "True", "r": a["roles"].replace(";", ", "), "e": a["empresa"],
            "u": [real.get(u, u) for u in urls[:3]], "n": [medio.get(u, "") for u in urls[:3]]})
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
    # "va hasta el N" y los meses completos dependen de la última nota bajada, no del día en que se genera
    with (RAIZ / "data" / "raw" / "noticias.jsonl").open(encoding="utf-8") as f:
        hasta = max(json.loads(l)["fecha"] for l in f)
    meta = dict(generado=datetime.date.today().isoformat(), hasta=hasta)
    datos = json.dumps({"rutas": rutas, "ataques": ataques, "distritos": distritos, "meta": meta},
                       ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    SALIDA.write_text(PLANTILLA.read_text(encoding="utf-8").replace("__DATOS__", datos), encoding="utf-8")
    con = {k: sum(a["p"] == k for a in ataques) for k in ("lugar", "distrito")}
    print(f"{len(ataques)} ataques ({con['lugar']} con lugar, {con['distrito']} por distrito) → "
          f"{SALIDA.relative_to(RAIZ)} ({SALIDA.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
