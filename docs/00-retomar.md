# Retomar

**Última actualización:** 2026-12-07 (sesiones 8 y 8b: textos del archivado largo procesados y rutas propuestas revisadas a mano, D-16). Leer primero `../CLAUDE.md`.

## En una frase
Base automática de ataques al transporte de Lima y Callao armada desde Google Noticias (356 hechos al 5-dic-2026; 71% de cobertura frente al Ministerio Público), con código de ruta ATU para el 82% de los ataques que mencionan empresa. **Los trazados oficiales de la ATU (445 rutas) ya están en GeoJSON y cruzados con los ataques** (`results/rutas_atu.md`). **Mapa publicado** (https://rodrigohermoza.github.io/Mapa_ataques_extorsion/): ataques urbanos ubicados (49 con lugar aproximado, 242 por distrito; D-12), con rutas candidatas acotadas al distrito y rutas propuestas para los ataques sin código (D-13). Rutas coloreadas por ataques del periodo, distritos coloreados por ataques o por el cambio entre años, tendencia de 3 meses y tabla por año (D-15), con filtro por mes/año y ▶ avance. Los interprovinciales quedan fuera (D-14). Sin datos personales del autor en lo público (D-11).

## Estado
**Repositorio:** https://github.com/rodrigohermoza/Mapa_ataques_extorsion (público, rama `main`). Commits con seudónimo (Mapa-crimen). Los titulares de noticias, aunque nombren a víctimas, se quedan públicos (D-08).

**Ataques** (`data/processed/ataques.csv`)
- Fuente: Google Noticias RSS (`params.json`, 3 consultas), ago-2024 → hoy. 2 076 notas → 356 hechos (12 interprovinciales, D-14). Sin IA.
- Cobertura frente al Ministerio Público (ataques con víctimas, ago-2024 a may-2026): 117/214 = 55%; **sin mototaxis ni taxis: 117/164 = 71%** (R-01, D-04).
- 87% con distrito y 63% con empresa. Columnas `codigos_ruta` y `cruce_ruta` (exacto / familia / oficial / aproximado).
- Actualización: **El autor corre `make diario` a mano los fines de semana** (D-06). Retoma desde la última nota bajada.

**Rutas**
- `data/processed/rutas_atu.csv`: **tabla oficial de 462 rutas** (Plan Regulador 2024, sección 14): código antiguo, código nuevo (1001–1462) y empresa, más los sobrenombres del blog infotransportenlima (386 de 462).
- `data/processed/lineas.csv`: directorio del blog (410 rutas con sobrenombre y empresa).
- **176 de 215 ataques con empresa (82%) tienen código de ruta.** Sin cruce: Z Buss, El Mandarino, Etcimosa, Acorsa, Midivisa.
- **Trazados oficiales de la ATU** (respuesta SAIP del 24-nov, exp. [n.° reservado]; crudos en `data/raw/atu/`):
  - `rutas_trazados.geojson`: 890 líneas (445 rutas × ida/vuelta) en lat/lon, simplificadas a ~5 m (2.5 MB).
  - `rutas_oficiales.csv`: 445 rutas con RUC, operador, tipo, flota, km, distritos y resolución. `fichas_atu.csv`: vías de cada itinerario (444; la ficha 1030 vino mal, P-09).
  - `ataques_por_ruta.csv`: catálogo de 494 rutas (413 vigentes, 32 nuevas, 49 retiradas) con ataques ponderados / posibles / seguros (D-10). `ataques_por_empresa.csv`: 103 empresas con ataques.
  - 140 rutas con algún ataque. Más atacadas (ponderado): 1388 San Pedro de Pamplona (6), 1084 Santo Cristo (5.5), 1471 Línea Peruana (5). Empresas: Santa Catalina y "Unidos de Pasajeros S.A. 73" (10 cada una).
  - 3 rutas atacadas ya no están autorizadas (1047, 1196, 1335): sin trazado actual.

**Entorno**
- Python estándar para todo, salvo `rutas_atu.py` y `fichas_atu.py` (pypdf 7.0.0 en `~/.venvs/Mapa-crimen`; `.venv` es un enlace).
- `make procesar` (~20 s + consultas nuevas a Nominatim) = lineas → rutas_atu → trazados_atu → fichas_atu → extraer → validar → cruce_rutas → ubicar → mapa. `make diario` = recolectar + procesar.

## Próximos pasos
- Si GitHub avisa por correo que falló "Publicar mapa": suele ser un error pasajero de Pages; relanzar con `gh run rerun <id>` (P-13).
- **Archivado de textos:** 214 textos archivados (434 notas en el registro de 2 076). Para seguir: `make archivar-largo` en segundo plano (hasta 12 h; log en `data/raw/archivo_texto.log`) y, al terminar, `make procesar` y commit. Mientras corra (`pgrep -f archivar.py`), no correr `make diario`.
1. Rutas propuestas: revisadas las de confianza alta y media (D-16; 3 confirmadas, 3 descartadas, en `data/manual/rutas_revisadas.csv`). Siguiente mejora: buscar la empresa también en el texto archivado. Por confirmar: posible duplicado SJM/VES del 19-nov (óvalo Cocharcas).
2. Ver si los tres ataques a Translima del 17 y 18 de noviembre son uno solo (P-12).
3. `make wayback` (copias en Internet Archive; ~20 h, por partes).
4. Mapa: hecho (D-15). Idea pendiente: ataques por habitante, que necesitaría la población por distrito del INEI (descarga a aprobar).
5. Mejorar la cobertura de Lima Este y Lima Noroeste (consultas con nombres de distritos).

## Límites conocidos
- El RSS de Google no es oficial; puede cambiar.
- La empresa sale solo del titular.
- El blog de sobrenombres no es oficial (la tabla de la ATU sí).
- Moovit queda descartado: sus condiciones prohíben armar bases con su contenido.
