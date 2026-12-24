"""Pruebas rápidas de las reglas y de los archivos generados: python3 -I scripts/probar.py (o make probar).

Falla (código 1) si una regla deja de dar lo esperado, si una corrección a mano ya no encuentra su hecho o si la
página quedó incompleta. Sin red. Los casos salen de errores reales (P-16 a P-19).
"""
import contextlib
import csv
import io
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import archivar  # noqa: E402
import extraer  # noqa: E402
import recolectar  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
fallas = []


def espera(que, da, debe):
    if da != debe:
        fallas.append(f"{que}: da {da!r}, debe ser {debe!r}")


for frase, debe in [("bus baleado en comas", False), ("chofer baleado en comas", True), ("balean a chofer de combi", True),
                    ("balean a chofer, sale ileso", False), ("ataque a combi sin dejar heridos", False),
                    ("disparan a bus y no hubo heridos", False), ("ataque a combi deja dos heridos", True),
                    ("bus lleno de pasajeros fue baleado", False),
                    ("lo balearon a horas de navidad sicarios atacan a chofer", True)]:
    espera(f"hay_lesion({frase!r})", extraer.hay_lesion(frase), debe)
for a, b, debe in [("linea 50", "linea 505", False), ("linea 10", "linea 104", False), ("linea 50", "linea 50", True),
                   ("etupsa", "etupsa 73", True), ("el triangulo", "triangulo", True)]:
    espera(f"misma_empresa({a!r}, {b!r})", extraer.misma_empresa(a, b), debe)
for a, b, debe in [("https://rpp.pe/lima/x-noticia-1715148", "https://web.archive.org/web/20261209000000/https://rpp.pe/lima/x-noticia-1715148", True),
                   ("https://rpp.pe/lima/x-noticia-1715148", "https://web.archive.org/web/20261209000000/https://rpp.pe/lima/otra-noticia-1700000", False)]:
    espera(f"misma_nota({a!r})", archivar.misma_nota(a, b), debe)

# canales directos: RSS y sitemap, hora de Lima, y la misma nota vista por Google
rss = ("<rss><item><title><![CDATA[Balean a chofer en Comas - video]]></title><link>https://x.pe/a</link>"
       "<pubDate>Thu, 24 Dec 2026 02:00:00 +0000</pubDate></item></rss>").encode()
mapa_sitio = ("<urlset><url><loc>https://x.pe/b</loc><news:news><news:publication><news:name>X</news:name></news:publication>"
              "<news:publication_date>2026-12-24T17:03:00-05:00</news:publication_date><news:title>Atacan bus &amp; huyen</news:title>"
              "</news:news></url></urlset>").encode()
espera("leer_canal (RSS)", [(n["titulo"], n["fecha"], n["url"]) for n in recolectar.leer_canal("Trome.com", rss)],
       [("Balean a chofer en Comas - video - Trome.com", "2026-12-23", "https://x.pe/a")])
espera("leer_canal (sitemap)", [(n["titulo"], n["fecha"]) for n in recolectar.leer_canal("X", mapa_sitio)], [("Atacan bus & huyen - X", "2026-12-24")])
espera("de_google", [archivar.de_google({"url": u}) for u in ("https://news.google.com/rss/articles/A", "https://trome.com/a")], [True, False])

# correcciones a mano: extraer.py avisa cuando una fila ya no encuentra su hecho
ataques = list(csv.DictReader((RAIZ / "data/processed/ataques.csv").open(encoding="utf-8")))
if (RAIZ / "data/raw/articulos").exists():
    antes = {p: p.read_bytes() for p in (extraer.SALIDA, extraer.SALIDA_NOTAS)}
    dicho = io.StringIO()
    try:
        with contextlib.redirect_stdout(dicho):
            extraer.main()
        nuevos = len(list(csv.DictReader(extraer.SALIDA.open(encoding="utf-8"))))
    finally:
        for p, b in antes.items():
            p.write_bytes(b)  # deja los archivos como estaban
    fallas += [l.strip() for l in dicho.getvalue().splitlines() if "aviso" in l.lower()]
    espera("hechos al volver a extraer", nuevos, len(ataques))
else:
    print("Sin data/raw/articulos/: no se prueban las correcciones a mano.")

# página
pagina = (RAIZ / "results/mapa.html").read_text(encoding="utf-8")
datos = json.JSONDecoder().raw_decode(pagina, pagina.index("const D = ") + 10)[0]
espera("ataques en la página", len(datos["ataques"]), sum(a["ambito"] == "urbano" for a in ataques))
espera("marcas sin reemplazar", re.findall(r"__[A-Z]+__", pagina), [])
espera("enlaces al repositorio (D-11)", re.findall(r"github\.(?:com|io)/[\w-]+", pagina), [])
espera("ids repetidos", len(ataques) - len({a["id"] for a in ataques}), 0)
trazados = json.loads((RAIZ / "results/rutas.js").read_text(encoding="utf-8")[len("window.TRAZADOS="):].rstrip(";\n"))
espera("rutas con trazado fuera del catálogo", [c for c in trazados if c not in datos["rutas"]], [])

print("\n".join("FALLA " + f for f in fallas) or f"Todo bien: {len(ataques)} hechos, {len(datos['ataques'])} en la página.")
sys.exit(bool(fallas))
