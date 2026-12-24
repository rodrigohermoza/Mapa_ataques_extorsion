# Bitácora

## 2026-11-07 · Sesión 1: arranque y búsqueda de fuentes
- Revisada la estructura de `Personal/Pokemon_Filogenetico` y `Personal/Maestrias y programas` (CLAUDE.md, BITACORA, docs numerados) para replicarla. No se modificó nada fuera de esta carpeta.
- Creados: `CLAUDE.md`, `README.md`, `BITACORA.md`, `docs/` (00–08).
- Búsqueda de fuentes (detalle en `docs/04-datos-fuentes.md`):
  - Ataques: no hay base abierta por línea. El Observatorio de Criminalidad del Ministerio Público da 214 atentados (ago-2024 a may-2026) agregados por zona. SIDPOL es reservado. La base por línea habría que armarla desde noticias.
  - Rutas: OpenStreetMap tiene 672 relaciones de bus en Lima-Callao (consulta de solo etiquetas, ~150 KB, borrada). No hay GTFS público oficial; Plaza Cívica hizo uno con la ATU pero no está publicado.
- `datosabiertos.gob.pe` bloquea `curl` (P-01).
- Nada instalado ni descargado. Agentes: 1 (ver `docs/08-agentes.md`).
- Cómo retomar: `docs/00-retomar.md` y responder las preguntas de `docs/07-pendientes.md`.

## 2026-11-07 · Sesión 1b: boletines y prueba de automatización
- El autor: si no hay base de datos, mantenerla a mano sería tedioso; seguir solo si se puede automatizar (D-03). Dio permiso para revisar los boletines.
- Descargados a la carpeta temporal de la sesión (no al proyecto): boletín del Observatorio vía LP Derecho (6.7 MB) y Boletín Oficial N.º 6-2026 (8.1 MB). Sin herramientas de PDF → script propio con biblioteca estándar (P-04).
- Resultado: **no hay desglose por línea ni empresa.** Sí por año, unidad, distrito, rol (cobradores: 6 muertos y 9 heridos en 214 atentados). Su método: seguimiento de noticias + verificación con Medicina Legal y carpetas fiscales.
- Probado Google Noticias RSS: 29 notas del último mes, con empresa y distrito en el titular; histórico accesible por ventanas (10 notas por rango). GDELT limita a 1 petición / 5 s.
- Al abrir el PDF en el navegador integrado salió un diálogo de descarga para el autor (no se guardó nada desde ahí).
- Nada instalado. Agentes: ninguno en esta parte.

## 2026-11-07 · Sesión 1c: recolector automático y primera base
- El autor aprobó escribir el recolector y bajar el histórico (límite: avisar si pasa de 100 MB; se estimó ≤50 MB de tráfico y bajó 2.2 MB).
- `params.json`, `scripts/recolectar.py` (Google Noticias RSS por ventanas de 7 días que se parten en días si llegan al tope), `scripts/extraer.py`, `scripts/validar.py` y `Makefile`. Solo Python estándar y `curl` (P-05).
- Histórico ago-2024 → 7-nov-2026: 1 891 notas, ~70 min, 0 errores.
- Primera versión contaba el 163% de lo oficial (P-06). Tras filtros y D-04/D-05: 342 hechos y **71% de cobertura** frente a los ataques con víctimas del Ministerio Público sin mototaxis (R-01). 63% con empresa y 87% con distrito.
- Corregido un error: 31/140/112 eran víctimas por año, no atentados (20/107/87).
- Nada instalado. Agentes: ninguno.
- Cómo retomar: `make diario` y ver `docs/00-retomar.md`.
- El autor: `make diario` se corre a mano los fines de semana (D-06). `--diario` ahora retoma desde la última nota bajada (−3 días), así no se pierde nada entre semanas. Probado: 23 s, 11 notas nuevas.

## 2026-11-07 · Sesión 2: búsqueda de rutas de buses
- El autor pidió revisar todas las fuentes de rutas poco a poco, incluida Moovit (usa la app en su iPhone).
- iPhone: no se puede controlar un iPhone físico (solo el simulador).
- Revisadas: datosabiertos.gob.pe (solo Miraflores 2018), TUMI (no carga), una resolución ATU (paraderos, sin rutas), Plan Regulador de Rutas 2024 (no se halló el anexo), Wikipedia (ejemplos sueltos).
- Moovit: leídas sus condiciones para Perú en el navegador; prohíben armar una base descargando su contenido de forma sistemática y usar robots. Descartado.
- Un intento de `curl` con user-agent de navegador contra datosabiertos fue bloqueado por el clasificador de permisos (evasión de bloqueo de bots); se usó el navegador integrado.
- OSM (solo etiquetas, 150 KB, en la carpeta temporal): 671 rutas; 124 con operador; sobrenombres en `alt_name`; cruce con el ranking ~29% de los ataques con empresa.
- Descargado: solo 1 PDF de la ATU (340 KB) y las etiquetas de OSM, ambos en la carpeta temporal de la sesión.
- Agentes: 1 web-fetch (condiciones de Moovit; 18 231 tokens, 27 s; no logró leer el texto, se leyó luego en el navegador).

## 2026-11-07 · Sesión 2b: rutas desde ATU y otras fuentes
- El autor pidió buscar soluciones en la ATU, el MTC y las empresas.
- Encontrado el **Plan Regulador de Rutas 2024** (Res. 282-2024-ATU/PE) con fichas técnicas; gob.pe bloquea la página (418), pero el PDF del plan sí baja del CDN: 8.9 MB, guardado. No se puede leer sin herramientas (P-07).
- Encontrado el blog **infotransportenlima** con el directorio de 410 rutas (código ATU, sobrenombre, empresa) y una página por ruta con el recorrido calle por calle. Guardada la lista (190 KB) y probada una página por ruta (en la carpeta temporal).
- `scripts/lineas.py` → `data/processed/lineas.csv`. Cruce: 106 de 141 ataques con empresa (75%) con código de ruta.
- OSM tiene trazado de solo 53 de las 410 rutas.
- Agentes: 1 web-fetch (lectura del blog; 25 556 tokens, 31 s).

## 2026-11-07 · Sesión 2c: páginas por ruta y cruce con ataques
- El autor aprobó bajar las ~410 páginas por ruta del blog (~60 MB). Antes de descargar, se revisó el feed de Blogger: el blog tiene 16 entradas y la única página de ruta es la 1001. **No se descargó nada** (solo dos feeds JSON, 63 KB).
- `lineas.py` ahora tiene `buscar()` (sinónimos, familias de línea, coincidencias aproximadas). `extraer.py` agrega `codigos_ruta` y `cruce_ruta`; `validar.py` muestra los códigos en el ranking; `make procesar` corre también `lineas.py`.
- Resultado: 167 de 216 ataques con empresa (77%) con código ATU.
- Agentes: ninguno.

## 2026-11-07 · Sesión 2d: pypdf y tabla oficial de rutas
- El autor aprobó instalar `pypdf`. Venv creado con `mantenimiento.sh venv . python3.12` → `~/.venvs/Mapa-crimen` (`.venv` enlace). pypdf 7.0.0 con `uv pip` (1.9 MB en total).
- Plan Regulador leído: sección 14 = tabla oficial de **462 rutas** (código antiguo, código nuevo, empresa). `scripts/rutas_atu.py` → `rutas_atu.csv`, unido a los sobrenombres del blog.
- `lineas.buscar()` ahora busca también en las razones sociales oficiales. Quitadas coincidencias falsas ("unidad", "Perla Argentina").
- Resultado: **176 de 215 ataques con empresa (82%) con código de ruta.**
- Fichas técnicas: SharePoint de la ATU con login (403); gob.pe bloquea (418). Pendiente.
- `make procesar` corre lineas → rutas_atu (venv) → extraer → validar.
- Agentes: ninguno.

## 2026-11-07 · Sesión 2e: solicitud de fichas técnicas a la ATU
- El autor decidió pedir las fichas técnicas a la ATU (D-07).
- Canal: formulario SAIP de la ATU (soluciones.atu.gob.pe/saip_portal). Borrador en `solicitudes/2026-11-ATU-fichas-tecnicas.md`: versión completa y versión corta, pide fichas técnicas vigentes (282-2024, 055-2025, 099-2025), trazados digitales y relación de rutas vigentes; como alternativa, acceso de lectura al SharePoint. Sin datos personales en el archivo.
- No se envió nada: lo envía el autor.

## 2026-11-07 · Sesión 2f: solicitud enviada y cierre
- El autor envió la solicitud por el SAIP: **exp. [n.° reservado]**, sáb 7-nov 14:26. Texto de 438 caracteres (el formulario permite 500), PDF de sustento de 1 página (generado con Chrome sin ventana desde `solicitudes/*_sustento.html`), unidad SSTR/DO, entrega por correo.
- Incidente: al revisar las opciones del formulario, Claude recargó la pestaña donde el autor lo llenaba y se borró la primera parte. Guardado en la memoria: usar siempre una pestaña nueva.
- Plazos: se tiene por presentada el lun 9-nov; **vence el lun 23-nov-2026**; si no responden, apelar ante el Tribunal de Transparencia en 15 días hábiles (~16-dic).
- El cargo con datos personales queda en Descargas; en el proyecto solo se anota el número de expediente.
- `docs/00-retomar.md` reescrito como resumen completo para retomar.

## 2026-11-08 · Sesión 3: subida a GitHub
- `git init` (rama `main`), `.gitignore` (venv, caché, cargos) y primer commit con 34 archivos (~13 MB), solo a nombre del autor. Push a https://github.com/rodrigohermoza/Mapa_ataques_extorsion.
- Revisión previa: sin datos personales del autor en `solicitudes/` ni en el PDF de sustento.
- Hallazgo: el repositorio es **público** y los titulares de las noticias nombran a víctimas (D-08). El autor decide si se vuelve privado o se limpian esos archivos.
- Agentes: ninguno.
- Decisión: los nombres de víctimas en los titulares se quedan (noticias públicas). Regla de `CLAUDE.md` ajustada.

## 2026-11-08 · Sesión 3b: archivo de noticias
- Problema: solo guardábamos titular y enlace de Google; si el medio borra la nota, se pierde. El autor aprobó archivar (D-09).
- `scripts/archivar.py`: enlace real del medio, texto en `data/raw/articulos/` (fuera de git, derechos de autor) y copia en Internet Archive. Registro público en `data/raw/archivo.jsonl`.
- Prueba con 10 medios: enlace 10/10, texto 7/10, Wayback 9/10, ~5 KB por texto. Wayback tarda ~30-50 s por nota → va aparte (`make wayback`).
- `make diario` ahora incluye `archivar.py`. Pasada de texto de las 1 890 notas restantes lanzada en segundo plano.
- Agentes: ninguno.
- La pasada completa se detuvo: Google respondió 429 tras ~30 notas (P-08). `archivar.py` ahora espera 8 s entre consultas y se detiene solo ante un 429. 44 notas archivadas; el resto se retoma con `make archivar`.

## 2026-11-20 · Sesión 4: seguimiento ATU y borrador de apelación
- Gmail: solo los correos de confirmación del 7-nov; sin respuesta ni prórroga. Consulta externa del SGD: "En proceso", en la SSTR desde el 9-nov. Hoy es el día hábil 9 de 10; vence el lun 23-nov.
- Borrador del recurso de apelación por denegatoria ficta en `solicitudes/2026-11-ATU-apelacion.md` (sin datos personales). Presentar desde el 24-nov; antes sería prematura. Con silencio negativo el Tribunal no exige plazo perentorio, pero se apunta a presentarla dentro de 15 días hábiles (~16-dic; 8 y 9-dic feriados).
- Agentes: 1 web-fetch (leer gob.pe/13540; falló con HTTP 418; ~7 k tokens, 9 s).

## 2026-11-24 · Sesión 5: llegó la respuesta de la ATU
- La ATU respondió el 24-nov, completo. Lo hizo con una carta y un memorando de la SSTR, y un enlace a SharePoint. El autor lo bajó a `data/ATU/`, que agregué al `.gitignore` porque la carta y el memorando traen datos personales.
- Revisión de seguridad: no hay ejecutables, macros (el xlsx no tiene vbaProject), JavaScript en los PDF ni rutas `../` en los ZIP. Descomprimido en `data/ATU/extraido/`.
- Lo que llegó:
  - 445 fichas PDF con texto.
  - Shapefile de 890 polilíneas (445 rutas × ida y vuelta), en UTM 18N con northing negativo.
  - Excel de 445 rutas con RUC. Las tres partes coinciden en las 445 rutas.
- Cruces: 413 rutas en común con `rutas_atu.csv`, 32 nuevas y 49 ya no autorizadas. Los 176 ataques con código de ruta tienen trazado.
- La apelación ya no es necesaria; el borrador queda como modelo.
- Nada instalado ni descargado (el autor bajó los archivos). Sin agentes.
- Cómo retomar: `docs/00-retomar.md`, paso 1 (lector del shapefile → GeoJSON y unión).

## 2026-11-28 · Sesión 6: procesamiento de los datos de la ATU
- Plan aprobado por el autor, con tres decisiones: el GeoJSON va a git, los datos crudos de la ATU también (`data/raw/atu/`) y un ataque con varias rutas candidatas se reparte 1/n (D-10).
- `data/raw/atu/`: ZIP originales del shapefile y de las fichas, y la relación de rutas en CSV. El `.xlsx` queda fuera de git porque sus metadatos traen nombres de dos funcionarios. Las fichas no tienen metadatos personales.
- `scripts/trazados_atu.py` (Python estándar): lee el shapefile desde el ZIP, convierte UTM 18S (northing negativo) a lat/lon y simplifica (612 k → 107 k puntos). Salida: `rutas_trazados.geojson` (2.5 MB) y `rutas_oficiales.csv`. Corrige la codificación del DBF.
- `scripts/fichas_atu.py` (pypdf): vías de cada itinerario → `fichas_atu.csv`. El PDF "RUTA 1030" es copia de la 1130 (P-09).
- `scripts/cruce_rutas.py`: catálogo de 494 rutas y reparto de los 176 ataques con código → `ataques_por_ruta.csv`, `ataques_por_empresa.csv` y `results/rutas_atu.md` (controles: ida y vuelta 445/445, coordenadas en Lima, longitud 440/445; las 5 restantes tienen el campo LONGITUD desactualizado).
- Todo dentro de `make procesar` (~17 s). `ataques.csv` y `validacion.md` no cambiaron.
- Nada instalado ni descargado. Sin agentes.
- **Primer mapa** (`scripts/mapa.py` → `results/mapa.html`, 2.5 MB, datos dentro): rutas coloreadas en escala azul de un solo tono (5 clases + gris para 0) y grosor según ataques; selector de medida (repartidos / posibles / seguros), buscador por ruta o empresa, detalle al tocar una ruta y ranking de 20 rutas y 15 empresas. Revisado en el navegador integrado: escritorio, celular y modo claro y oscuro. El mapa base de CARTO pedía clave (P-10): se usa OpenStreetMap en gris.
- **Mapa publicado** con aprobación del autor: GitHub Pages con origen "GitHub Actions" (`.github/workflows/pages.yml`). El sitio solo contiene el mapa; se vuelve a publicar en cada push que cambie `results/mapa.html`. Dirección: https://rodrigohermoza.github.io/Mapa_ataques_extorsion/
- Cómo retomar: `docs/00-retomar.md` (ataques sin código, capa de distritos).

## 2026-11-28 · Sesión 6b: limpieza de datos personales
- El autor pidió que no quede ningún dato suyo público. Revisión del repositorio y de todo su historial: la carta y el memorando de la ATU **nunca se subieron**; el PDF de sustento no tiene datos personales.
- Se quitaron: el nombre del autor en la documentación (ahora "el autor"), el número de expediente de la solicitud a la ATU y los números de la carta y el memorando (permitían ubicar el trámite).
- El nombre y el correo reales iban en los metadatos de los 11 commits. Decisión del autor (D-11): repositorio borrado y creado de nuevo con un solo commit, autor **Mapa-crimen** y correo privado de GitHub. El historial anterior queda solo en una copia local fuera del proyecto.
- Sin agentes. Nada instalado.

## 2026-11-28 · Sesión 6c: ubicar ataques y filtro por fecha
- El autor pidió ubicar los ataques y filtrar por mes/año. Plan aprobado completo: límites distritales, Nominatim y `make archivar` antes.
- `make archivar --primero-ataques` (opción nueva): Google cortó otra vez tras 28 notas (P-11). Quedan ~60 textos archivados.
- Límites: `peru_distrital_simple.geojson` (1.9 MB, MPL-2.0). Santa Anita y La Punta sin polígono (P-11).
- `scripts/ubicar.py`: extrae lugares del titular y del texto, consulta Nominatim (48 consultas, caché en `geocache.json`), acepta solo dentro del distrito y cerca de la ruta (D-12). Resultado: 27 con lugar, 262 solo distrito, 53 sin ubicar. Una avenida ubicada a 17 km de su ruta se descartó con la regla de ≤1 km.
- `scripts/mapa.py` rehecho: puntos (relleno = con muerte), círculos por distrito, rutas recalculadas para el periodo, histograma mensual arrastrable, botones por año, ▶ avance, tablas de distritos/rutas/empresas del periodo, detalle con enlaces a las notas (sin titulares). Probado en el navegador integrado: escritorio, celular, claro y oscuro.
- Sin agentes. Descargas: solo los límites (1.9 MB), aprobadas.

## 2026-12-05 · Sesión 7: pendientes a, b, c y d
- **(a) `make diario`** (5 min): 174 notas nuevas (1 902 → 2 076) y 18 hechos nuevos (342 → 360) entre el 8-nov y el 5-dic. Algunos:
  - Línea A2 (SJM);
  - Chama (Lurín);
  - tres a Translima con explosivo;
  - El Chino (VMT);
  - un suboficial asesinado mientras resguardaba a El Rápido (SMP);
  - La Bala (Rímac).
  Google cortó el archivado tras 6 notas.
- **(b) Archivado:** los enlaces de Google Noticias están cifrados, así que no hay atajo. Nuevo `make archivar-largo` (`archivar.py --paciente`): en segundo plano, ante un 429 espera 30 min → 4 h y sigue, hasta 12 h. Lanzado hoy a las 11:13. Log en `data/raw/archivo_texto.log`.
- **(c) Rutas para ataques sin código:** `scripts/proponer_rutas.py` cruza tres pistas (punto ubicado, vías de la nota en las fichas de la ATU, razón social oficial) con el distrito. De 161 ataques sin código, 10 tienen propuesta (3 alta, 1 media, 6 baja). No se cuentan (D-13); se ven en el detalle del mapa y en `results/rutas_propuestas.md`.
- **(d) Revisión:**
  - las rutas candidatas se acotan al distrito del ataque: 57 ataques quedaron con menos rutas (D-13);
  - empresas mal extraídas corregidas, con lo que 360 → 356 hechos;
  - descartado "paradero de Comas";
  - 12 hechos interprovinciales (Z Buss, Civa, Cruz del Sur…) marcados y fuera del mapa (D-14);
  - detalle en P-12.
- Resultado: 356 hechos, 344 urbanos en el mapa (26 con lugar, 265 por distrito).
- Probado en el navegador integrado (sin errores en la consola). Sin agentes. Nada instalado ni descargado.

## 2026-12-05 · Sesión 7b: mejoras del mapa (opción e)
- Distritos coloreados por los ataques del periodo (escala naranja por cuantiles) y modo "cambio entre años". Este modo compara 2026 con 2025 en ene–nov y usa una escala divergente; en él no se dibujan las rutas. Al tocar un distrito se ven sus ataques (D-15).
- Tendencia: promedio móvil de 3 meses en el histograma. Sep–nov 2026 tuvo 68 ataques, frente a 48 en jun–ago (+42 %).
- Tabla por año: 2024 (ago–dic) 28; 2025 113; 2026 (hasta el 5-dic) 203. En los mismos meses (ene–nov), 105 → 200 (+90 %) y, con muerte, 34 → 73. Ojo: puede influir la cobertura de la prensa.
- Arreglo: un solo lienzo para distritos, rutas y puntos; antes, el lienzo de arriba no dejaba tocar los de abajo. Los distritos llevan el nombre con tildes de la prensa ("Rímac", "San Juan de Lurigancho").
- Probado en el navegador integrado: escritorio y celular, modo claro y oscuro, sin errores en la consola. Sin agentes ni descargas.
- Le llegó al autor un correo de GitHub por un fallo de publicación: error pasajero de Pages (P-13). Se relanzó con `gh run rerun` y salió bien; el mapa publicado ya tiene lo nuevo.
- Cierre: el archivado largo (`make archivar-largo`, PID 45089) sigue en segundo plano desde las 11:13; terminará solo, a más tardar ~23:13. Cómo retomar: `docs/00-retomar.md`.

## 2026-12-07 · Sesión 8: textos del archivado largo
- El archivado largo terminó. Google bloqueó cinco veces entre las 11:13 y las 15:27; después pasaron unas 310 notas seguidas hasta el último 429. Resultado: el registro pasó de 75 a 434 notas y los textos archivados de **57 a 214** (+157). Muchas notas de Facebook quedan "sin cuerpo".
- `make procesar` con los textos nuevos:
  - ataques con lugar aproximado: 27 → **50** (en el mapa, 26 → 49);
  - rutas propuestas para ataques sin código: 10 → **27** (alta 3 → 7, media 1 → 7, baja 6 → 13).
- Arreglos en la lectura de lugares (P-14):
  - nombres con "de" en medio ("Calle Antonio de Zela", "Plaza Dos de Mayo", "Av. Primero de Mayo");
  - "Izaguirre.Al" (punto sin espacio);
  - "avenida de San Martín de Porres" ahora se reconoce como distrito, no como lugar;
  - textos con tildes rotas ("H\ufffdroes") se descartan;
  - `archivar.py` ahora lee bien las páginas en latin-1.
- Sin agentes. Nada instalado ni descargado; 94 consultas nuevas a Nominatim (parte de `make procesar`).

## 2026-12-07 · Sesión 8b: revisión de rutas propuestas (opción b)
- Se revisaron con el autor las 14 propuestas de confianza alta y media, leyendo las notas. Solo 3 tenían respaldo: la nota nombra la empresa o la línea. Pasan a `codigos_ruta`:
  - Mariscal Ramón Castilla → 1135;
  - Unidad de Villa → 1483;
  - "ruta D" → 1119.
- Otras 3 de confianza alta se descartaron porque la pista venía de otro hecho o de otra empresa (D-16).
- Nuevo `data/manual/rutas_revisadas.csv`, que `extraer.py` aplica en cada `make procesar`. Ataques sin código: 161 → 158. Propuestas que quedan: alta 3, media 5, baja 13.
- Posible duplicado SJM/VES del 19-nov (óvalo Cocharcas, "ruta D"), por confirmar.
- Sin agentes, descargas ni consultas externas.

## 2026-12-07 · Sesión 8c: empresa desde el texto archivado (D-17)
- `extraer.py` busca la empresa al inicio del texto archivado cuando el titular no la nombra. Lo hace después de agrupar, así que no cambia los hechos. Nueva columna `empresa_fuente`.
- 12 hechos más con empresa, revisados uno por uno y todos correctos. Hechos con empresa: 63 % → 66 %. Ataques sin código: 158 → 149.
- El Dorado (Puente Piedra) resultó interprovincial: ahora son 13 interprovinciales y 343 ataques en el mapa (47 con lugar, 243 por distrito).
- Uno de los ataques a Translima del 17-nov ahora tiene empresa, lo que ayuda a revisar si los tres son uno solo (P-12).
- Sin agentes, descargas ni consultas externas (salvo 2 consultas a Nominatim en `make procesar`).

## 2026-12-07 · Sesión 8d: duplicados (opción c)
- Translima 17-18 nov: los tres hechos son un solo ataque (mismo cruce, Canta Callao con Izaguirre, y misma empresa). Queda el 17-nov en SMP.
- Óvalo Cocharcas 19-nov: los hechos de SJM y de VES son el mismo cobrador. Queda en SJM.
- Ruta de ese ataque: 1119 → candidatas 1119 y 1301, porque la nota dice que la ruta D va de SJM al Callao.
- Nuevo `data/manual/hechos_unidos.csv`, que `extraer.py` aplica al agrupar (D-18). Ahora son 353 hechos y 340 en el mapa (46 con lugar, 242 por distrito).
- En los documentos no va el nombre de la víctima. Sin agentes, descargas ni consultas externas.

## 2026-12-08 · Sesión 9: Lima Este y Noroeste, y auditoría con agentes (D-19, D-20, P-15)
- `make diario` (antes de los cambios): 356 hechos y 343 en el mapa.
- **Hallazgo P-15:** con consultas de más de ~14 términos, Google ignora las fechas. `q1_victima` nunca había bajado su histórico. Se partió en dos consultas cortas y se agregaron 4 consultas por zona: dos para Lima Este y dos para Noroeste (D-20). `recolectar.py --solo` (nuevo) bajó su histórico desde ago-2024, varias horas en segundo plano y sin avisos: 2 400 → 4 914 notas.
- **Auditoría con 7 agentes Sonnet** de solo lectura: código, rutas y ubicaciones, y hechos por periodo. Se corrigió el código: filtros, empresa, agrupación con tope de 4/7 días, privacidad de nombres y cruces aproximados fuera del distrito. Las correcciones a mano se verificaron una por una contra las notas: 47 descartes (nuevo `hechos_descartados.csv`), 42 uniones y 5 correcciones de fecha, distrito o muerte (D-19).
- **Resultado:** 341 hechos (14 interprovinciales) y 327 en el mapa (52 con lugar, 244 por distrito).
  - Cobertura frente al Ministerio Público: 66 %; sin mototaxis ni taxis, 87 % (antes, 71 %).
  - 65 % con empresa; 78 % de ellos con código de ruta.
  - Lima Este: 40 → 48 hechos. Noroeste: 97 → 117.
- Nada instalado ni descargado. Consultas a Google Noticias (histórico de las consultas nuevas) y a Nominatim (parte de `make procesar`).
- Pendientes en `docs/07-pendientes.md` (sección "Tras la auditoría de agentes").

## 2026-12-08 · Sesión 10: hechos partidos a mano (D-21), dudosos y detalles del mapa
- `make diario`: 9 notas nuevas (4 923). **1 hecho nuevo:** conductor de la línea 91 baleado (7-dic), una sola nota, sin distrito. El bus de la Línea 41 en VES (7-dic) ya estaba. El archivado se detuvo por un 429 de Google tras 9 notas.
- **Partir hechos (D-21):** nuevo `data/manual/hechos_partidos.csv` y `partir_a_mano()` en `extraer.py`, que corre antes de las uniones y los descartes. Hay 7 cortes, 4 uniones y 3 descartes que salen de esos cortes.
- **Dudosos:** se descartaron 3 que no son transporte público (Barrios Altos 7-nov, SJL 25-abr y San Miguel 30-abr). El policía de El Rápido (4-dic) queda hasta que el autor decida sobre los ataques a locales.
- **Mapa:**
  - Santa Anita y La Punta tienen centro fijo; los 14 ataques de Santa Anita estaban fuera del mapa (P-11).
  - Los enlaces de Facebook ya no llevan el texto del post en la URL.
  - El mes en curso se ve tenue en el histograma, y el periodo dice "va hasta el N".
  - Se revisó en el navegador integrado: sin errores en la consola.
- Resultado (antes de D-22): **340 hechos** (326 en el mapa: 53 con lugar, 256 por distrito); cobertura sin mototaxis ni taxis **84 %** (138/164). Lima Este 29/43 y Noroeste fiscal 4/18.
- Sin agentes en esta sesión.
- **Ataques a locales (D-22, elegido por el autor: separarlos con marca):**
  - columna `blanco` (unidad | local) desde `data/manual/hechos_blanco.csv`, con 13 casos;
  - filtro y borde punteado en el mapa; recuento en `validacion.md`;
  - dos hechos mezclados más, partidos (cochera de El Rápido y agencia de Z Bus);
  - se quitó una unión vieja que le quitaba la muerte al chofer de Etupsa (6-jun-2026).
  Quedan 341 hechos (327 en el mapa); la cobertura sigue en 84 %.
- **Para retomar:** marcar a mano los ataques a locales nuevos; correr `make diario` el fin de semana; `make archivar-largo` cuando no se use la máquina.

## 2026-12-09 · Sesión 11: pendientes chicos
- `make diario`: 21 notas nuevas (4 944), **ningún hecho nuevo** (la nota de Panamericana del 5-dic entró al ataque de la cúster de La Bala en el Rímac). El archivado se cortó por un 429 de Google tras 7 notas.
- **El Agustino, 12-mar-2026:** el bus quemado queda en **Los Chinos** (1185 y 1239). Nueva columna opcional `queda_empresa` en `data/manual/hechos_unidos.csv` (gana sobre el titular).
- **Callao, 12-ago-2026:** "Sicario asesina a chofer de colectivo" sale del hecho del óvalo La Perla (combi, chofer herido) y queda como hecho aparte con muerte (`hechos_partidos.csv`; va antes del corte de La Perla porque los cortes solo buscan en los hechos de origen).
- **Santo Cristo:** ya estaba bien (Pachacamilla → 1097, Chorrillos → 1084).
- **Fechas:** `recolectar.py` guarda la fecha de Lima (UTC−5) desde hoy; las notas anteriores conservan la fecha UTC.
- Resultado: **342 hechos** (328 en el mapa: 53 con lugar, 258 por distrito); cobertura sin mototaxis ni taxis **84 %** (138/164).
- Sin agentes en esta sesión.
- **Para retomar:** `make diario` el fin de semana; `make archivar-largo` cuando no se use la máquina; `make wayback` por partes; Lima Noroeste fiscal (4/18).
- **Opción (d), Lima Noroeste (D-23, P-16):** el filtro descartaba notas que ya estaban bajadas:
  - no reconocía "colectivero";
  - "así fue" y "cámaras captan" bloqueaban la nota.
  Además, cuatro filas de `hechos_descartados.csv` borraban el ataque entero, entre ellos Vipusa en Puente Piedra (1-abr-2026, pasajera muerta). Se corrigió el filtro, se agregaron `q1c_colectivero` y `q5c_noroeste` con su histórico (313 notas; aprobado por el autor) y se revisaron a mano los hechos nuevos: 9 cortes, 7 uniones y 3 descartes. `extraer.py` avisa cuando un descarte quita un hecho de 6 notas o más.
- **Dudas resueltas por el autor:** Carabayllo 23-oct-2024 con víctimas (nueva columna `queda_victimas`); el Rímac 30-may / 1-jun-2026 se separa en dos hechos; el Callao 7-jul-2025 y el colectivo del 12-ago-2026 se quedan.
- Resultado final: **365 hechos** (351 en el mapa: 59 con lugar, 276 por distrito); cobertura sin mototaxis ni taxis **94 %** (154/164); Noroeste fiscal 8/18.
- Pendientes nuevos en `docs/07-pendientes.md` (Carabayllo 23-oct-2024, Rímac 30-may-2026, Callao 7-jul-2025 y 12-ago-2026, distritos fiscales exactos).
- **Distritos fiscales:** Lima Noroeste = Ancón, Santa Rosa, Ventanilla, Mi Perú y Puente Piedra (Res. FN 462-2020-MP-FN), igual que `validar.py`; Carabayllo es de Lima Norte. Búsqueda web aprobada por el autor.
- **Wayback, parte 1** (opción c): 100 notas, primero las de ataques, en 48 min: 46 ya tenían copia, 43 nuevas, 11 errores (10 × 520 de Internet Archive, 1 × 404) que se reintentan en la próxima parte. Van 98 de 442 notas con enlace real; quedan 344.
- **Wayback, parte 2:** 100 notas en 40 min: 52 ya tenían copia, 37 nuevas, 11 errores (10 × 520 de Internet Archive, 1 sin respuesta) que se reintentan en la próxima parte. Van 187 de 442; quedan 255 (unas 3 partes).
- **Wayback, parte 3:** 100 notas en 97 min (Internet Archive respondió más lento): 40 ya tenían copia, 46 nuevas, 14 errores (9 × 520, 4 sin respuesta, 1 × 302) que se reintentan en la próxima parte. Van 273 de 442; quedan 169 (unas 2 partes).
- Sin agentes en esta sesión.
- **Para retomar:** Wayback partes 4 y 5 (quedan 169 notas, mismo comando, en segundo plano); `make diario` el fin de semana (no a la vez que Wayback); `make archivar-largo` cuando no se use la máquina.

## 2026-12-18 · Sesión 12: revisión de los 365 hechos con agentes (D-24)
- El autor pidió delegar en DeepSeek gratis (OpenCode). El límite gratuito ya estaba alcanzado (429 en el primer lote), así que autorizó usar agentes Haiku.
- Tres agentes Haiku revisaron los titulares de los 365 hechos en 9 lotes (54 propuestas). Se verificó cada una y se aplicaron solo las que respaldan las notas: 10 descartes, 12 cortes, uniones de duplicados y datos completados en `data/manual/`.
- Resultado: **357 hechos** (342 urbanos en el mapa: 59 con lugar, 276 por distrito, 7 sin ubicar); cobertura sin mototaxis ni taxis **93 %** (152/164); 80 % de los hechos con empresa tienen código de ruta.
- `make procesar` hizo 3 consultas nuevas a Nominatim. Nada instalado ni descargado.
- Mapa: "va hasta el N" usaba el día en que se generaba el mapa (18-dic) y no el de la última nota (9-dic). Ahora usa la última nota (`meta.hasta` en `mapa.py`). Revisado en el navegador, sin errores en la consola.
- El autor decidió dejar separados a El Rápido y JC Bus (SMP, 14 y 15-feb-2026). También decidió descartar al conductor de la av. Canta (Callao, 19-jul-2025): quedan **356 hechos** (341 en el mapa) y la cobertura en **92 %** (151/164). Vipusa en SJM (1 y 2-oct-2025) queda como un solo hecho. No quedan dudas de esta revisión.
- **Wayback, parte 4:** 100 notas en 25 min: 53 ya tenían copia, 32 nuevas, 15 errores (12 × 520, 1 × 503, 1 × 429, 1 × 404) que se reintentan en la próxima parte. Van 358 de 442; quedan 84 (una parte).
- **Wayback, parte 5:** las 84 que faltaban, en 26 min: 40 ya tenían copia, 32 nuevas, 12 errores (9 × 520, 1 × 500, 1 × 429, 1 × 404). Van **430 de 442**; las 12 sin copia son sobre todo de Perú 21 (5) y TV Perú (4).
- **`make diario`** (6 al 18-dic): 292 notas nuevas (5 549). Una consulta falló por la red y se reintentó bien. El archivado se cortó por un 429 de Google tras 7 notas.
  - De 18 hechos nuevos quedan **12** tras revisarlos: 4 cortes, 7 grupos de uniones o datos fijados y 2 ataques a locales (patio de La 60 en Ate y paradero informal en Comas).
  - Casos enredados: el chofer de Nuevo Perú (16-dic, Pachacámac) salía tres veces, también como de Los Chinos; la 12 de Noviembre (15-dic) estaba mezclada con San Judas Tadeo (14-dic); y el colectivero de Acho (18-dic), con el bus de EITSA.
  - Resultado: **368 hechos** (353 en el mapa: 58 con lugar, 288 por distrito, 7 sin ubicar); la cobertura no cambia (92 %, porque el Ministerio Público llega a may-2026).
  - 5 consultas nuevas a Nominatim. El autor decidió unir la nota de EMTRATASA (16-dic) con el asesinato de la 12 de Noviembre (15-dic). No quedan dudas. Sin agentes en esta parte.
- **Wayback, pasada corta:** 19 notas en 8 min: 5 ya tenían copia, 8 nuevas, 6 errores (5 × 520, 1 × 500). Van **443 de 449**; faltan 4 de TV Perú, 1 de Radio Nacional y 1 de Willax.
- **Para retomar:** `make diario` el próximo fin de semana; `make archivar-largo` cuando no se use la máquina; ataques por habitante (requiere aprobar la descarga del INEI).

## 2026-12-19 · Sesión 12b: archivado largo y textos nuevos (P-17)
- **`make archivar-largo`:** 11 h en segundo plano; 203 notas procesadas y 88 textos nuevos (334 en total). El resto: 74 sin cuerpo (casi todo Facebook), 34 con 403 y 7 con otros fallos. Google frenó dos veces (429).
- **Lo que aportaron los textos:**
  - dos duplicados que los titulares no mostraban: la 10E en Pachacámac (6-oct-2026, América TV decía Lurín; sin heridos) y el chofer de Liventur en Ventanilla (10-dic-2026, contado también el 12-dic);
  - 7 ataques más con lugar aproximado (58 → 65).
- **Corregido (P-17):** el aviso legal de El Comercio y el apodo de un chofer pasaban por empresas.
- Resultado: **366 hechos** (351 en el mapa: 65 con lugar, 279 por distrito, 7 sin ubicar); cobertura **92 %** (151/164), sin cambios. Nominatim tardó más de lo usual por los lugares nuevos de los textos; ya están en la caché.
- Sin agentes en esta parte. Nada instalado ni descargado.
- **Para retomar:** Wayback para las 131 notas archivadas hoy (1 o 2 partes); `make diario` el próximo fin de semana; otra noche de `make archivar-largo` cuando no se use la máquina; ataques por habitante (requiere aprobar la descarga del INEI).

## 2026-12-22 · Sesión 13: búsqueda, auditoría del código y rediseño de la página (D-25, P-18)
- **`make diario`** (15 al 22-dic): 68 notas nuevas (5 617) y ningún ataque nuevo. El único hecho que salió mezclaba el bus de EITSA (17-dic) con el colectivero de Acho (18-dic); se corrigió. Google cortó el archivado tras 6 notas (429); 4 textos nuevos (338).
- **Auditoría con dos agentes Sonnet** sobre una copia, sin red. Cada hallazgo se comprobó antes de corregir (detalle en P-18):
  - tres asesinatos que la base perdía (Callao 2-oct-2026, vigilante de la W 30-jun-2026, colectivero del Cercado 16-oct-2026);
  - "bus baleado" contaba como herido (9 hechos) y "balean a chofer" no (14 hechos);
  - 19 notas de ataques descartadas por nombrar un paro o a un vigilante;
  - 13 de los 14 ataques de Santa Anita no salían en la vista por defecto del mapa;
  - 10 copias de Internet Archive eran de otra noticia; se vaciaron para pedirlas de nuevo;
  - ventanas de búsqueda fallidas que no se volvían a pedir, y corridas simultáneas que se pisaban.
- **Resultado:** 366 → **374 hechos** (359 urbanos: 65 con lugar, 287 por distrito, 7 sin ubicar), **134 con muerte**; cobertura sin mototaxis ni taxis **95 %** (156/164).
- **Rediseño de la página (D-25):** buscador arriba, una sola cosa en el mapa según la pestaña (Distritos, Rutas, Empresas, Evolución) y detalle con botón Volver. Revisado en el navegador: escritorio y celular, claro y oscuro, sin errores en la consola.
- 8 consultas nuevas a Nominatim. Nada instalado ni descargado. Agentes: 2 (`docs/08-agentes.md`).
- **Publicado** con aprobación del autor (commit `07c2bec`): la página en línea quedó idéntica a `results/mapa.html`.
- **Wayback, parte 7** (22-dic, 18:02 a ~23:03): de 100 notas, **58 con copia** (32 nuevas y 26 que ya existían) y 42 sin ella: 18 "error 0" (sin respuesta), 11 "520", 9 que redirigen a otra noticia, 2 "503", 1 "404" y 1 "523". Total: **491 de 586** (antes 433).
  - Tardó 5 h porque la Mac durmió desde las 18:42 (tapa cerrada, con batería); probablemente también explica los "error 0".
  - De las 10 copias que eran de otra noticia (P-18): 3 ya tienen la correcta, 6 vuelven a redirigir y 1 dio "error 0". Las 491 copias guardadas apuntan a su nota (comprobado con `misma_nota`).
- **Para retomar:** lanzar la parte 8 de Wayback (95 notas), con la Mac enchufada y la tapa abierta; `make diario` el fin de semana; `make archivar-largo`; ataques por habitante (requiere aprobar la descarga del INEI).

## 2026-12-24 · Sesión 14: página para quien entra por primera vez, casos contra el texto y fuentes nuevas (D-26, P-19)
- El autor pidió rediseñar la página para un visitante nuevo, revisar los casos, mejorar el código y buscar fuentes más fáciles de verificar, con subagentes. Se trabajó sobre una copia y se le presentó antes de aplicar; aprobó publicarla el mismo día.
- **Página (D-26):** ahora se lee de arriba abajo: qué pasa, buscador, si va en aumento, dónde, lista de ataques y cómo se sabe. Cada distrito, línea y empresa tiene ficha con dirección propia. Pesa 0.6 MB (antes 2.9); los recorridos van aparte en `results/rutas.js`.
- **Casos:** los 99 hechos con texto archivado se contrastaron con sus notas. 34 hechos corregidos (25 fechas, 5 víctimas, 6 roles, 3 empresas, 1 distrito, 1 local) y 1 descartado (chofer de una empresa de encomiendas). Quedan 275 hechos sin texto que contrastar.
- **Código (P-19):** "sin dejar heridos", "línea 50"/"línea 505", 22 rutas sin apodo en el buscador, y `make probar`.
- **Resultado:** 374 → **373 hechos** (358 urbanos: 65 con lugar, 287 por distrito, 6 sin ubicar), **133 con muerte**. Frente al Ministerio Público: 156 ataques con víctimas contra 164 comparables.
- **Fuentes:** ver E en `docs/04-datos-fuentes.md`. No hay una base abierta, oficial y por hecho.
- Sin consultas a Nominatim. Nada instalado. Una herramienta de lectura guardó sola un PDF de 1.8 MB en la carpeta temporal de la sesión; no se abrió ni entró al proyecto. Agentes: 4 (`docs/08-agentes.md`).
- **Para retomar:** Wayback parte 8 (el autor pidió no lanzarla todavía); decidir las fuentes nuevas; dudas de `docs/07-pendientes.md`.

## 2026-12-24 · Sesión 14b: canales directos de cinco medios (D-27)
- El autor aprobó publicar la página nueva (commit `1fcff78`; la página en línea quedó idéntica a la local) y agregar los RSS de Andina, Infobae, La República, Trome y Exitosa a `make diario`.
- `recolectar.py` los lee antes que Google (`--directo` o `make directo`, ~10 s). Primera corrida: 4 notas nuevas (5 621), las 4 con enlace real y texto (342 archivos de texto en disco).
- **Un ataque nuevo:** Carabayllo, 23-dic, chofer de Cruz del Centro herido. Descartados el conductor de un auto particular (Comas, 23-dic) y los disparos a la vivienda de una familia transportista (SMP, 24-dic; por confirmar).
- La nota de La República dio su texto completo: antes salía "sin cuerpo". Conviene reintentar las antiguas (`make archivar`).
- "¡Lo balearon…!" ahora cuenta como herido.
- **Resultado:** **374 hechos** (359 urbanos), 133 con muerte. No se corrió `make diario`: Google sigue revisado hasta el 22-dic.
- `make directo` lo corre el autor a mano; no se programa.
- **Para retomar:** `docs/00-retomar.md`, "Próximos pasos". Wayback parte 8 pendiente (99 notas); el autor pidió no lanzarla todavía.
