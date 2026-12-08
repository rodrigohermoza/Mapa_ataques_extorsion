"""Propone rutas para los ataques sin código de ruta (D-13).

Para cada ataque de ataques.csv sin `codigos_ruta` junta tres pistas:
  1. punto: si ubicar.py lo ubicó en un lugar, las rutas que pasan a ≤300 m de ese punto;
  2. vía: las vías nombradas en el titular o en el texto archivado (Avenida X, Jirón Y…) que
     aparecen en el itinerario de la ficha técnica de la ATU (fichas_atu.csv);
  3. empresa: el nombre de la prensa dentro de la razón social oficial (rutas_oficiales.csv).
Si el ataque tiene distrito, solo cuentan las rutas cuyo trazado entra en ese distrito.
Las pistas se cruzan (intersección cuando hay más de una). Confianza según cuántas rutas quedan:
alta ≤2, media ≤5, baja ≤10; con más de 10 no se propone nada.

Las propuestas NO entran al reparto de ataques por ruta (D-10): son para revisar a mano.
Salida: data/processed/rutas_propuestas.csv y results/rutas_propuestas.md.
Python estándar, sin consultas a la red.
"""
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ubicar  # noqa: E402  (mismas funciones de geometría y de extracción de lugares)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
P = RAIZ / "data" / "processed"
R = RAIZ / "results"
DIST_PUNTO = 300  # m
MAX_CANDIDATAS = 10
TIPOS_VIA = (r"\b(AVENIDA|AV|JIRON|JR|CALLE|CARRETERA|AUTOPISTA|VIA EXPRESA|VIA|OVALO|PUENTE|PASAJE|"
             r"PROLONGACION|ALAMEDA|MALECON|ACCESO|AUXILIAR|INTERCAMBIO VIAL|PLAZA|REPUBLICA)\b")
VACIAS = {"DE", "DEL", "LA", "LAS", "LOS", "EL", "Y"}
GENERICAS = {"LIMA", "PERU", "CENTRAL", "NORTE", "SUR", "ESTE", "OESTE", "PRINCIPAL", "NUEVA"}


def nombre_via(v):
    """'AVENIDA REPÚBLICA DE ARGENTINA (GIRO…)' → 'ARGENTINA'; 'Av. Néstor Gambetta' → 'NESTOR GAMBETTA'.
    Sin tipo de vía, tildes, paréntesis ni artículos, para que la prensa y la ficha coincidan."""
    v = re.sub(r"\(.*", "", ubicar.norm(v))
    v = re.sub(TIPOS_VIA, " ", v)
    v = re.sub(r"[^A-Z0-9 ]", " ", v)
    return " ".join(t for t in v.split() if t not in VACIAS)


def confianza(n):
    return "alta" if n <= 2 else "media" if n <= 5 else "baja" if n <= MAX_CANDIDATAS else ""


def main():
    rutas = {}
    for f in json.loads((P / "rutas_trazados.geojson").read_text(encoding="utf-8"))["features"]:
        rutas.setdefault(f["properties"]["ruta"], []).extend(f["geometry"]["coordinates"])  # MultiLineString
    oficiales = {r["ruta"]: r for r in csv.DictReader((P / "rutas_oficiales.csv").open(encoding="utf-8"))}
    vias = {}  # nombre de vía → rutas cuyo itinerario la usa
    for r in csv.DictReader((P / "fichas_atu.csv").open(encoding="utf-8")):
        for v in r["vias"].split(" | "):
            n = nombre_via(v)
            if len(n) >= 4 and n not in GENERICAS:
                vias.setdefault(n, set()).add(r["ruta"])

    por_distrito = ubicar.rutas_por_distrito(rutas)  # distrito → rutas cuyo trazado entra en él

    ubicados = {r["id"]: r for r in csv.DictReader((P / "ataques_ubicados.csv").open(encoding="utf-8"))}
    textos = ubicar.textos_por_ataque()
    filas = []
    for a in csv.DictReader((P / "ataques.csv").open(encoding="utf-8")):
        if a["codigos_ruta"].strip() or a.get("ambito") == "interprovincial":
            continue
        d = ubicar.norm(a["distrito"])
        d = ubicar.ALIAS.get(d, d)
        en_d = por_distrito.get(d)  # None si no hay distrito (o sin polígono)
        pistas, usadas = [], []
        u = ubicados.get(a["id"], {})
        if u.get("precision") == "lugar":
            lon, lat = float(u["lon"]), float(u["lat"])
            cerca = {c for c, ls in rutas.items() if ubicar.dist_a_ruta(lon, lat, ls) <= DIST_PUNTO}
            if cerca:
                pistas.append(cerca)
                usadas.append(f"punto ({u['lugar']})")
        ts, _ = textos(a["urls"].split())
        for lugar in ubicar.lugares(" \n".join(ts))[:4]:
            n = nombre_via(lugar)
            if n in vias:
                c = vias[n] & en_d if en_d is not None else vias[n]
                if c:
                    pistas.append(c)
                    usadas.append(f"vía {lugar}")
        e = a["empresa"].upper().strip()
        e = re.sub(r"^(EL|LA|LOS|LAS|LINEA)\s+", "", ubicar.norm(e))
        if len(e) >= 5:
            pat = re.compile(rf"\b{re.escape(e)}\b")
            c = {k for k, r in oficiales.items() if pat.search(ubicar.norm(r["operador"]))}
            if c and en_d is not None:
                c &= en_d
            if c:
                pistas.append(c)
                usadas.append(f"empresa {a['empresa']}")
        cand = set.intersection(*pistas) if pistas else set()
        dudosa = False
        if pistas and not cand:  # pistas que no coinciden: quedarse con la más precisa, con menos confianza
            cand = min(pistas, key=len)
            usadas = [usadas[pistas.index(cand)] + " (las demás pistas no coinciden)"]
            dudosa = True
        conf = confianza(len(cand)) if cand else ""
        if a["cruce_ruta"] == "propuesta descartada":  # revisada a mano (data/manual/rutas_revisadas.csv, D-16)
            conf, usadas = "", usadas + ["descartada a mano (D-16)"]
        if dudosa and conf:
            conf = {"alta": "media", "media": "baja", "baja": "baja"}[conf]
        filas.append({"id": a["id"], "fecha": a["fecha"], "distrito": a["distrito"], "empresa": a["empresa"],
                      "pistas": "; ".join(usadas), "n_candidatas": len(cand),
                      "rutas_propuestas": " ".join(sorted(cand)) if conf else "", "confianza": conf,
                      "rutas_en_distrito": len(en_d) if en_d is not None else "", "titular": a["titular"]})

    with (P / "rutas_propuestas.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    cuenta = {k: sum(f["confianza"] == k for f in filas) for k in ("alta", "media", "baja")}
    sin_pista = sum(not f["pistas"] for f in filas)
    descartadas = sum("descartada a mano" in f["pistas"] for f in filas)
    muchas = sum(bool(f["pistas"]) and not f["confianza"] for f in filas) - descartadas
    lin = ["# Rutas propuestas para ataques sin código (D-13)", "",
           "Generado por `scripts/proponer_rutas.py`. **No entran al conteo por ruta (D-10)**: son pistas para "
           "revisar a mano. Pistas: punto ubicado (rutas a ≤300 m), vías nombradas en la nota que están en la "
           "ficha técnica de la ruta, y nombre de la empresa en la razón social oficial; siempre dentro del "
           "distrito del ataque.", "",
           f"- Ataques sin código: **{len(filas)}**",
           f"- Con propuesta: alta (≤2 rutas) **{cuenta['alta']}**, media (3–5) **{cuenta['media']}**, "
           f"baja (6–10) **{cuenta['baja']}**",
           f"- Con pistas pero más de {MAX_CANDIDATAS} rutas posibles: {muchas}",
           f"- Sin ninguna pista (solo distrito o nada): {sin_pista}",
           f"- Propuestas descartadas tras leer las notas: {descartadas} "
           "(y las confirmadas pasan a `codigos_ruta`; ver `data/manual/rutas_revisadas.csv`, D-16)", "",
           "| Fecha | Distrito | Empresa (prensa) | Confianza | Rutas | Pistas |", "|---|---|---|---|---|---|"]
    orden = {"alta": 0, "media": 1, "baja": 2}
    for f in sorted((f for f in filas if f["confianza"]), key=lambda f: (orden[f["confianza"]], f["fecha"])):
        lin.append(f"| {f['fecha']} | {f['distrito']} | {f['empresa']} | {f['confianza']} | "
                   f"{f['rutas_propuestas']} | {f['pistas']} |")
    (R / "rutas_propuestas.md").write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(f"{len(filas)} ataques sin código: propuesta alta {cuenta['alta']}, media {cuenta['media']}, "
          f"baja {cuenta['baja']}; demasiadas rutas {muchas}; sin pistas {sin_pista}; descartadas {descartadas} → results/rutas_propuestas.md")


if __name__ == "__main__":
    main()
