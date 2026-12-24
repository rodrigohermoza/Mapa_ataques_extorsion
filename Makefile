# Mapa-crimen: tubería sin IA y sin paquetes (solo Python estándar + curl)
PY = python3 -I
PYV = .venv/bin/python -I  # venv del proyecto (pypdf)

.PHONY: diario directo probar procesar historico archivar archivar-largo wayback ver

# Fines de semana: trae lo nuevo desde la última nota bajada y regenera todo (~20–60 s)
diario:
	$(PY) scripts/recolectar.py --diario
	$(PY) scripts/archivar.py
	$(MAKE) procesar

# Titulares → hechos → comparación con el Ministerio Público → cruce con las rutas de la ATU
procesar:
	$(PY) scripts/lineas.py
	$(PYV) scripts/rutas_atu.py
	$(PY) scripts/trazados_atu.py
	$(PYV) scripts/fichas_atu.py
	$(PY) scripts/extraer.py
	$(PY) scripts/cruce_rutas.py
	$(PY) scripts/validar.py > /dev/null  # después: cruce_rutas.py acota los códigos de ataques.csv
	$(PY) scripts/ubicar.py
	$(PY) scripts/proponer_rutas.py
	$(PY) scripts/mapa.py
	$(PY) scripts/probar.py
	@echo "Listo: ataques.csv, ataques_por_ruta.csv, results/validacion.md, results/rutas_atu.md y results/mapa.html"

# Titulares recientes de los canales de cinco medios (~10 s). Guardan de unas horas a 3 días: correrlo entre
# semana evita perder notas; make diario también los lee.
directo:
	$(PY) scripts/recolectar.py --directo

# Pruebas de las reglas y de la página (~10 s, sin red). También corren al final de make procesar
probar:
	$(PY) scripts/probar.py

# Rehace el histórico desde ago-2024 (~70 min, ~2 MB). No borra lo ya bajado.
historico:
	$(PY) scripts/recolectar.py --desde 2024-08-01

# Guarda enlace real + texto de cada nota nueva (~5 s por nota; textos solo en disco, D-09)
archivar:
	$(PY) scripts/archivar.py --reintentar --primero-ataques

# Archivo largo sin vigilancia (P-11): ante un 429 espera 30 min, 1 h, 2 h, 4 h… y sigue, hasta 12 h.
# Corre en segundo plano aunque se cierre la terminal; avance en data/raw/archivo_texto.log.
# No correr make diario ni make archivar mientras siga (ver: pgrep -f archivar.py).
archivar-largo:
	nohup $(PY) scripts/archivar.py --reintentar --primero-ataques --paciente --horas 12 \
		>> data/raw/archivo_texto.log 2>&1 &
	@echo "Archivando en segundo plano; avance: tail -f data/raw/archivo_texto.log"

# Copias en Internet Archive de lo archivado (~30-50 s por nota). Se puede cortar con Ctrl+C y retomar.
wayback:
	$(PY) scripts/archivar.py --wayback

# Ver el mapa en http://127.0.0.1:8765/mapa.html (Ctrl+C para cerrar). Con doble clic también abre,
# pero OpenStreetMap puede negar el mapa base a páginas sin dirección web (file://).
ver:
	@echo "Abre http://127.0.0.1:8765/mapa.html"
	$(PY) -m http.server 8765 --bind 127.0.0.1 --directory results
