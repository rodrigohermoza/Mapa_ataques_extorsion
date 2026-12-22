"""Recolecta titulares de Google Noticias (RSS) sobre ataques al transporte en Lima y Callao.

Solo biblioteca estándar. Guarda cada nota una sola vez en data/raw/noticias.jsonl.

Uso:
    python3 -I scripts/recolectar.py --diario              # desde la última nota bajada (-3 días)
    python3 -I scripts/recolectar.py --desde 2024-08-01    # histórico (ventanas adaptativas)
    python3 -I scripts/recolectar.py --desde 2024-08-01 --solo q4_este   # histórico de una consulta nueva

Google Noticias devuelve ~10 notas por consulta en fechas antiguas, así que el histórico
parte en ventanas de 7 días y, si una ventana llega al tope, la divide en días.
"""
import argparse
import datetime as dt
import email.utils
import json
import pathlib
import subprocess
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "data" / "raw" / "noticias.jsonl"
PENDIENTES = RAIZ / "data" / "raw" / "ventanas_pendientes.json"  # solo en disco: lo que falló o quedó a medias
PARAMS = json.loads((RAIZ / "params.json").read_text(encoding="utf-8"))
CONSULTAS = PARAMS["consultas"]
PAUSA = PARAMS.get("pausa_segundos", 1.5)
TOPE = 9  # si una ventana devuelve >= TOPE notas, se divide
# Lima no tiene horario de verano: UTC-5 todo el año. Las notas de la noche (19-24 h) caían
# al día siguiente cuando se usaba la fecha UTC del RSS; las bajadas antes del 2026-12-09 siguen así.
LIMA = dt.timezone(dt.timedelta(hours=-5))
UA = "Mozilla/5.0 (Macintosh) mapa-crimen/0.1"



def pedir(consulta, desde=None, hasta=None, when=None):
    q = consulta
    if when:
        q += f" when:{when}"
    else:
        q += f" after:{desde.isoformat()} before:{hasta.isoformat()}"
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": q, "hl": "es-419", "gl": "PE", "ceid": "PE:es-419"})
    for intento in range(4):
        try:
            # curl en vez de urllib: el Python de python.org no trae certificados (P-05)
            r = subprocess.run(["curl", "-sfL", "-m", "30", "-A", UA, url],
                               capture_output=True, check=True)
            raiz = ET.fromstring(r.stdout)
            break
        except Exception as e:  # red o límite de tasa: esperar y reintentar
            espera = 10 * (intento + 1)
            print(f"  error ({e}); reintento en {espera}s", file=sys.stderr)
            time.sleep(espera)
    else:
        return None
    time.sleep(PAUSA)
    notas = []
    for it in raiz.iter("item"):
        fecha = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
        notas.append({
            "titulo": it.findtext("title", "").strip(),
            "medio": it.findtext("source", "").strip(),
            "fecha": fecha.astimezone(LIMA).date().isoformat(),
            "url": it.findtext("link", "").strip(),
            "guid": it.findtext("guid", "").strip(),
        })
    return notas


def cargar_vistos():
    vistos = set()
    if SALIDA.exists():
        for linea in SALIDA.open(encoding="utf-8"):
            vistos.add(json.loads(linea)["guid"])
    return vistos


def leer_pendientes():
    return [tuple(x) for x in json.loads(PENDIENTES.read_text(encoding="utf-8"))] if PENDIENTES.exists() else []


def anotar_pendientes(ventanas):
    if not ventanas:
        PENDIENTES.unlink(missing_ok=True)
        return
    tmp = PENDIENTES.with_suffix(".tmp")
    tmp.write_text(json.dumps(ventanas, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(PENDIENTES)


def guardar(notas, vistos, consulta_id):
    nuevas = 0
    with SALIDA.open("a", encoding="utf-8") as f:
        for n in notas:
            if n["guid"] in vistos:
                continue
            vistos.add(n["guid"])
            n["consulta"] = consulta_id
            n["recolectado"] = dt.date.today().isoformat()
            f.write(json.dumps(n, ensure_ascii=False) + "\n")
            nuevas += 1
    return nuevas


def ventana(consulta_id, consulta, desde, hasta, vistos, fallos):
    notas = pedir(consulta, desde, hasta)
    if notas is None:
        fallos.append((consulta_id, desde.isoformat(), hasta.isoformat()))
        return 0
    fuera = sum(not (desde - dt.timedelta(days=2) <= dt.date.fromisoformat(n["fecha"]) <= hasta + dt.timedelta(days=2))
                for n in notas)
    if fuera > len(notas) / 2:  # P-15: con consultas largas Google ignora after:/before:
        print(f"  AVISO {consulta_id}: {fuera} de {len(notas)} notas fuera de {desde}–{hasta}; "
              "Google ignoró las fechas (consulta demasiado larga, P-15)", file=sys.stderr, flush=True)
        if consulta_id not in {f[0] for f in fallos}:
            fallos.append((consulta_id, "fechas ignoradas", ""))
        return guardar(notas, vistos, consulta_id)
    total = guardar(notas, vistos, consulta_id)
    dias = (hasta - desde).days
    if len(notas) >= TOPE and dias > 1:
        d = desde
        while d < hasta:
            total += ventana(consulta_id, consulta, d, d + dt.timedelta(days=1), vistos, fallos)
            d += dt.timedelta(days=1)
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=dt.date.fromisoformat)
    ap.add_argument("--hasta", type=dt.date.fromisoformat, default=dt.date.today() + dt.timedelta(days=1))
    ap.add_argument("--diario", action="store_true")
    ap.add_argument("--solo", nargs="+", metavar="CONSULTA",
                    help="solo estas consultas de params.json (p. ej. al agregar una nueva al histórico)")
    a = ap.parse_args()
    consultas = {k: v for k, v in CONSULTAS.items() if not a.solo or k in a.solo}
    if a.solo and len(consultas) != len(a.solo):
        ap.error(f"consultas desconocidas: {set(a.solo) - set(CONSULTAS)}")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    vistos = cargar_vistos()
    fallos = []
    if a.diario:
        # se corre a mano los fines de semana (D-06): retomar desde la última nota bajada,
        # con 3 días de margen por notas publicadas tarde (las repetidas se descartan)
        ultima = max((json.loads(l)["fecha"] for l in SALIDA.open(encoding="utf-8")), default=None) \
            if SALIDA.exists() else None
        a.desde = (dt.date.fromisoformat(ultima) - dt.timedelta(days=3)) if ultima \
            else dt.date.today() - dt.timedelta(days=7)
        print(f"Actualizando desde {a.desde} (última nota: {ultima})")
    if not a.desde:
        ap.error("usar --diario o --desde AAAA-MM-DD")
    # --diario retoma desde la última nota de CUALQUIER consulta: si una falló o se cortó la corrida, sus días
    # no se volvían a pedir. Por eso cada ventana queda anotada hasta que responde (P-18).
    plan, d = [v for v in leer_pendientes() if v[0] in CONSULTAS], a.desde
    if plan:
        print(f"Primero, {len(plan)} ventanas pendientes de otra corrida")
    while d < a.hasta:
        h = min(d + dt.timedelta(days=7), a.hasta)
        plan += [(cid, d.isoformat(), h.isoformat()) for cid in consultas]
        d = h
    plan = list(dict.fromkeys(plan))
    anotar_pendientes(plan)
    nuevas = 0
    for i, (cid, d1, d2) in enumerate(plan):
        malas = []
        nuevas += ventana(cid, CONSULTAS[cid], dt.date.fromisoformat(d1), dt.date.fromisoformat(d2), vistos, malas)
        fallos += malas
        anotar_pendientes([f for f in fallos if f[2]] + plan[i + 1:])
        if i + 1 == len(plan) or plan[i + 1][1:] != (d1, d2):
            print(f"{d1} → {d2}: {nuevas} nuevas (total {len(vistos)})", flush=True)
            nuevas = 0
    if fallos:
        print(f"AVISO: {len(fallos)} ventanas fallaron y se pedirán de nuevo en la próxima corrida: {fallos}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
