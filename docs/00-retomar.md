# Retomar

**Última actualización:** 2026-12-24 (sesión 14b: canales directos de cinco medios, D-27; sesión 14: página para visitantes nuevos, D-26, y casos contra el texto, P-19; sesión 13: auditoría del código y rediseño de la página, D-25 y P-18; sesión 12: revisión de los 365 hechos con agentes Haiku, D-24; sesión 11: filtro ampliado a colectiveros, descartes que borraban ataques corregidos y 2 consultas nuevas, D-23 y P-16; pendientes chicos; sesión 10: hechos partidos a mano D-21, ataques a locales marcados D-22, dudosos descartados y detalles del mapa; antes, sesión 9: D-19, D-20, P-15). Leer primero `../CLAUDE.md`.

## En una frase
Base automática de ataques al transporte de Lima y Callao armada desde Google Noticias y cinco medios (374 hechos, con Google revisado hasta el 22-dic-2026; 156 con víctimas frente a 164 comparables del Ministerio Público, sin comparar caso por caso), con código de ruta ATU para el 80% de los ataques que mencionan empresa. **Los trazados oficiales de la ATU (445 rutas) ya están en GeoJSON y cruzados con los ataques** (`results/rutas_atu.md`). **Mapa publicado** (https://rodrigohermoza.github.io/Mapa_ataques_extorsion/): 359 ataques urbanos, 353 ubicados (65 con lugar aproximado, 288 por distrito; D-12), con rutas candidatas acotadas al distrito y rutas propuestas para los ataques sin código (D-13). Resumen, buscador, gráfico por mes, mapa con lista, y una ficha por distrito, ruta y empresa (D-26). Los interprovinciales quedan fuera (D-14). Sin datos personales del autor en lo público (D-11).

## Estado
**Repositorio:** https://github.com/rodrigohermoza/Mapa_ataques_extorsion (público, rama `main`). Commits con seudónimo (Mapa-crimen). Los titulares de noticias, aunque nombren a víctimas, se quedan públicos (D-08).

**Ataques** (`data/processed/ataques.csv`)
- Fuente: canales directos de cinco medios (D-27, `make directo`; solo lo reciente) y Google Noticias RSS (`params.json`, 10 consultas cortas: víctima, colectivero, unidad, empresa, Lima Este y Noroeste; D-20, D-23), ago-2024 → hoy. 5 621 notas → 374 hechos (15 interprovinciales, D-14). Duplicados, seguimientos, hechos mezclados y errores corregidos a mano (`data/manual/`, D-18, D-19, D-21 y D-24). Sin IA en la tubería.
- Cobertura frente al Ministerio Público (ataques con víctimas, ago-2024 a may-2026): 156/214 = 73%; **sin mototaxis ni taxis: 156/164 = 95%** (R-01, D-04; cociente de cantidades, no una comparación caso por caso, P-19). Lima Noroeste fiscal 10/18 (era 4/18). Desde D-23 cuentan los colectiveros: el Ministerio Público incluye 36 ataques a colectivos (minivan y auto).
- 98% con distrito y 64% con empresa; 18 ataques a locales, patios o paraderos marcados en la columna `blanco` (D-22) (10 de ellos, desde el texto archivado: D-17). Columnas `codigos_ruta` y `cruce_ruta` (exacto / familia / oficial / aproximado).
- Actualización: **El autor corre `make diario` a mano los fines de semana** (D-06). Retoma desde la última nota bajada de Google.

**Rutas**
- `data/processed/rutas_atu.csv`: **tabla oficial de 462 rutas** (Plan Regulador 2024, sección 14): código antiguo, código nuevo (1001–1462) y empresa, más los sobrenombres del blog infotransportenlima (386 de 462).
- `data/processed/lineas.csv`: directorio del blog (410 rutas con sobrenombre y empresa).
- **192 de 241 ataques con empresa (80%) tienen código de ruta.** Sin cruce: Z Buss, El Mandarino, Etcimosa, Acorsa, Midivisa.
- **Trazados oficiales de la ATU** (respuesta SAIP del 24-nov, exp. [n.° reservado]; crudos en `data/raw/atu/`):
  - `rutas_trazados.geojson`: 890 líneas (445 rutas × ida/vuelta) en lat/lon, simplificadas a ~5 m (2.5 MB).
  - `rutas_oficiales.csv`: 445 rutas con RUC, operador, tipo, flota, km, distritos y resolución. `fichas_atu.csv`: vías de cada itinerario (444; la ficha 1030 vino mal, P-09).
  - `ataques_por_ruta.csv`: catálogo de 494 rutas (413 vigentes, 32 nuevas, 49 retiradas) con ataques ponderados / posibles / seguros (D-10). `ataques_por_empresa.csv`: 96 empresas con ataques.
  - 128 rutas con algún ataque. Más atacadas (ponderado): 1388 San Pedro de Pamplona (6), 1185 Los Chinos (5.5), 1180 Nueva América (5). Empresas: Santa Catalina (10) y Translima (10).
  - Ninguna ruta retirada queda con ataques: todas las atacadas tienen trazado.

**Entorno**
- Python estándar para todo, salvo `rutas_atu.py` y `fichas_atu.py` (pypdf 7.0.0 en `~/.venvs/Mapa-crimen`; `.venv` es un enlace).
- `make procesar` (~20 s + consultas nuevas a Nominatim) = lineas → rutas_atu → trazados_atu → fichas_atu → extraer → cruce_rutas → validar → ubicar → proponer_rutas → mapa → probar. `make diario` = recolectar + procesar.

## Próximos pasos
- **Rutina del autor (a mano):** `make directo` entre semana (~10 s, solo guarda notas nuevas) y `make diario` el fin de semana. Después, revisar los hechos nuevos antes de subir: duplicados, mezclados, autos particulares, locales, fuera de Lima, fecha y víctimas según el texto.
- **Siguiente, a elegir:** Wayback parte 8; textos de La República; dudas de datos; mapa de Latina o solicitud al Ministerio Público; ataques por habitante.
- Si GitHub avisa por correo que falló "Publicar mapa": suele ser un error pasajero de Pages; relanzar con `gh run rerun <id>` (P-13).
- **Archivado de textos:** 342 textos archivados (607 notas en el registro de 5 621 bajadas); 33 notas de La República sin texto se pueden reintentar. Para seguir: `make archivar-largo` en segundo plano (hasta 12 h; log en `data/raw/archivo_texto.log`) y, al terminar, `make procesar` y commit. Mientras corra (`pgrep -f archivar.py`), no correr `make diario`.
1. Rutas propuestas: revisadas las de confianza alta y media (D-16; 3 confirmadas, 3 descartadas, en `data/manual/rutas_revisadas.csv`).
2. Copias en Internet Archive: **491 de 590 hechas** (parte 7 cerrada el 22-dic-2026). Quedan 99: 54 sin pasar por Wayback y 45 por reintentar (18 "error 0", 13 "520", 9 que redirigen a otra noticia, 5 con otros errores). Siguiente: **parte 8** (el autor pidió el 24-dic no lanzarla todavía), con la Mac enchufada y la tapa abierta (en la 7 durmió y tardó 5 h). Las que redirigen (RPP, Exitosa, Facebook) y las de TV Perú y Perú 21 quizá nunca se puedan copiar. Correr otra cuando haya notas nuevas archivadas (`python3 -I scripts/archivar.py --wayback --primero-ataques --limite 100 > data/raw/wayback_parteN.log 2>&1` en segundo plano; 25 a 100 min cada una según responda Internet Archive; los errores se reintentan solos; no correr `make diario` mientras tanto). Al terminar cada parte: anotar el conteo en `BITACORA.md`, actualizar este número y `docs/07-pendientes.md`, y commit de `data/raw/archivo.jsonl`.
3. Página: rediseñada para visitantes nuevos (D-26); los recorridos van en `results/rutas.js`; el diseño se cambia en `scripts/mapa_plantilla.html` y se regenera con `python3 -I scripts/mapa.py`. Si el navegador muestra la versión vieja, abrir `mapa.html?v=2`. Idea pendiente: ataques por habitante, que necesitaría la población por distrito del INEI (descarga a aprobar).
4. Lima Este y Noroeste: hecho (D-20). Hechos mezclados: partidos a mano (D-21).
5. Revisión con agentes: hecha (D-24) y código auditado (P-18, P-19); 99 hechos contrastados con el texto de sus notas. Quedan dudas menores al final de `docs/07-pendientes.md`.
6. Ataques a locales: marcados (D-22). Al revisar `make diario`, si sale uno nuevo contra un local, patio o paradero, agregarlo a `data/manual/hechos_blanco.csv`. Lo demás está en `docs/07-pendientes.md`.

## Límites conocidos
- El RSS de Google no es oficial; puede cambiar.
- La empresa sale del titular o del inicio del texto archivado (D-17).
- La fecha del hecho es la de la primera nota publicada (se corrige a mano cuando se sabe). Las notas bajadas hasta el 8-dic-2026 llevan fecha UTC; las nuevas, fecha de Lima.
- Si un hecho junta dos ataques, se parte a mano con `data/manual/hechos_partidos.csv` (D-21).
- Ninguna consulta debe pasar de ~14 términos con OR: Google ignora las fechas (P-15).
- El blog de sobrenombres no es oficial (la tabla de la ATU sí).
- Moovit queda descartado: sus condiciones prohíben armar bases con su contenido.
