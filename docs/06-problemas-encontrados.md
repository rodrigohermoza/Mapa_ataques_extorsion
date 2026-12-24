# Problemas encontrados

Bitácora de lo que falló de verdad. Formato: síntoma, causa, resolución, lección.

---

## P-01 — `datosabiertos.gob.pe` bloquea `curl`
**Fecha:** 2026-11-07 · **Estado:** abierto

**Síntoma:** la API CKAN (`/api/3/action/package_search`) no devuelve JSON y la búsqueda web devuelve HTTP 418.

**Causa:** protección contra bots.

**Resolución:** pendiente; revisar con el navegador integrado.

**Lección:** para portales del Estado, probar primero en el navegador.

---

## P-02 — Overpass responde 406 sin User-Agent
**Fecha:** 2026-11-07 · **Estado:** resuelto

**Síntoma:** `curl` a `overpass-api.de` devolvía una página "406 Not Acceptable".

**Resolución:** enviar un User-Agent propio (`-A "mapa-crimen-research/0.1"`).

---

## P-05 — El Python de python.org no verifica certificados HTTPS
**Fecha:** 2026-11-07 · **Estado:** resuelto

**Síntoma:** `urllib` falla con `CERTIFICATE_VERIFY_FAILED`.

**Causa:** el instalador de python.org no ejecutó `Install Certificates.command`.

**Resolución:** el recolector llama a `curl` (que usa los certificados del sistema). No se instaló `certifi`.

---

## P-06 — Sobreconteo: 163% del total oficial
**Fecha:** 2026-11-07 · **Estado:** resuelto

**Causa:** notas sin distrito que no se unían a su hecho, buses de orquestas, robos, pedradas, notas de seguimiento policial, resúmenes ("tres atentados en 24 horas"), Jicamarca (fuera de Lima Metropolitana) y ataques sin víctimas.

**Resolución:** filtros en `extraer.py`, D-04 y D-05 → 71% (R-01).

**Lección:** validar siempre contra el total oficial; un conteo alto es tan sospechoso como uno bajo.

---

## P-07 — El Plan Regulador de la ATU no se puede leer sin herramientas
**Fecha:** 2026-11-07 · **Estado:** resuelto

**Síntoma:** de 101 páginas salen solo 6 600 caracteres sin códigos de ruta.

**Causa:** fuentes con codificación Identity-H (hace falta el mapa ToUnicode) y mucho contenido en imágenes.

**Resolución:** El autor aprobó `pypdf`. Instalado pypdf 7.0.0 en `~/.venvs/Mapa-crimen` (Python 3.12, 1.9 MB; `.venv` es un enlace) con `uv pip`, porque el venv creado con `uv` no trae `pip`. Con eso se leyó la tabla de equivalencias (B7). **Resuelto.**

---

## P-03 — LP Derecho devuelve 403 a lectores automáticos
**Fecha:** 2026-11-07 · **Estado:** abierto. El artículo del Observatorio hay que leerlo en el navegador.

---

## P-04 — Leer PDF sin herramientas instaladas
**Fecha:** 2026-11-07 · **Estado:** resuelto (parcial)

**Síntoma:** no hay `pdftotext`, `pdftoppm` ni `pypdf`; el lector de PDF de Claude necesita poppler. Abrir el PDF en el navegador integrado disparó un diálogo de descarga.

**Resolución:** script propio con biblioteca estándar (`zlib` + regex sobre los operadores de texto). Funciona para el boletín del Observatorio; el Boletín Oficial N.º 6 usa fuentes con códigos (sale texto parcial). Cuidado: aplicar la regex a flujos de imagen grandes cuelga el script (se filtra por `BT` y tamaño).

**Lección:** si se van a leer muchos PDF, pedir aprobación para `poppler` (brew).

## P-08 — Google limita el decodificado de enlaces (429)
**Fecha:** 2026-11-08

En la pasada completa de `archivar.py`, tras ~30 notas a ~2 s entre consultas, Google respondió 429 y redirigió a `google.com/sorry` (página de "tráfico inusual" con CAPTCHA). Las 300 notas siguientes quedaron como "sin enlace real". El RSS siguió respondiendo (200).

**Solución:** no se intenta saltar el bloqueo. `archivar.py` espera `pausa_google_segundos` (8 s, en `params.json`) entre consultas, se **detiene** al primer 429 y reintenta solo esas notas en la próxima corrida. Se borraron del registro las 302 notas marcadas por el bloqueo. Si vuelve a pasar con 8 s, subir la pausa o correr el histórico por partes (`--limite 200`).

## P-09 — Detalles en los datos de la ATU
**Fecha:** 2026-11-28

1. **Proyección mal declarada:** el `.prj` dice UTM 18N, pero los northing son negativos (−1.38 a −1.30 millones). Es UTM 18S con el falso norte de 10 000 km ya restado: se convierte sin sumar nada. Resultado dentro de Lima (lat −12.49 a −11.73).
2. **Codificación mezclada en el DBF:** latin-1 con partes en UTF-8 ("NÂ°") y letras de otra página de códigos (MARAÐON, JIRËN). `trazados_atu.py` lo corrige (Ð/ð → Ñ, Ë → Ó).
3. **Ficha mal nombrada:** el PDF "RUTA 1030.pdf" es copia de la ficha 1130. `fichas_atu.py` la descarta; para la 1030 solo queda el shapefile. Se podría pedir la ficha correcta a la ATU.
4. **Campo LONGITUD desactualizado** en 5 rutas (1005, 1057, 1286, 1338, 1341): la ficha coincide con el largo del trazado, no con el campo.

## P-10 — El mapa base de CARTO pide clave
**Fecha:** 2026-11-28

Las teselas `basemaps.cartocdn.com` respondieron con "API KEY REQUIRED". Se cambió a las teselas estándar de OpenStreetMap con un filtro CSS gris (y uno invertido en modo oscuro), con su atribución. Su política de uso permite el tráfico bajo de un proyecto así; si el mapa se vuelve popular habrá que buscar otro proveedor gratuito.

## P-11 — Límites sin polígono y nuevo bloqueo de Google
**Fecha:** 2026-11-28

1. En `peru_distrital_simple.geojson`, **Santa Anita y La Punta** no tienen geometría (y Mi Perú no existe: la fuente es anterior a 2014). Para esos dos, "dentro del distrito" se aproxima como ≤3 km del centro; no se dibuja su límite. Nominatim no devolvía nada para "Distrito de Santa Anita", así que sus 14 ataques quedaban fuera del mapa. Desde el 2026-12-08, `ubicar.py` usa un centro fijo aproximado (`CENTROS_FIJOS`, ±500 m).
2. `make archivar` volvió a recibir 429 de Google tras 28 notas (pausa de 8 s). Se agregó `--primero-ataques` para que lo poco que se archive en cada corrida sea lo que sirve para ubicar ataques. Con solo ~60 textos archivados, la mayoría de los lugares sale del titular: 27 ataques con lugar, 262 solo con distrito, 53 sin ubicación. Cada `make diario` archivará unas 25 notas más y `ubicar.py` las aprovechará.

## P-12 — Revisión de lugares y cruces (2026-12-05)
**Fecha:** 2026-12-05

1. **Google bloquea con muy pocas notas:** en `make diario`, el archivado recibió 429 tras solo 6 notas, porque la recolección había hecho antes ~40 consultas RSS. Los enlaces de Google Noticias están cifrados (`AU_yqL…`), así que hace falta Google para sacar el enlace real. Se agregó `make archivar-largo` (`--paciente`): ante un 429 espera 30 min, 1 h, 2 h, hasta 4 h, y sigue por hasta 12 h en segundo plano. El avance queda en `data/raw/archivo_texto.log`. No se debe correr `make diario` mientras siga activo: los dos escriben `archivo.jsonl`.
2. **"Paradero de Comas"** se ubicaba en un paradero cualquiera de Comas. Ahora un lugar del tipo "X de <distrito>" se descarta.
3. **Empresas mal extraídas:**
   - "línea El Triángulo" daba "linea el";
   - "empresa 10 E" daba "10 e" (ahora "linea 10e");
   - "Etupsa Línea A" daba "etupsa linea" (ahora "etupsa");
   - "JC. La víctima" daba "jc. la";
   - "bus Los Olivos" daba "olivos" (ahora se descarta);
   - "bus El Chino" no se detectaba.
   Al corregirlas se unieron 4 notas que eran el mismo hecho: 360 → 356 hechos.
4. **"Avenida Colonial" en el Callao:** Nominatim la ubica como Av. Óscar R. Benavides fuera del polígono del distrito Callao, así que el ataque del 2026-07-20 quedó en la Av. Argentina, que es la siguiente vía de la nota. Queda así, con error de ~1 km.
5. **Translima, 17-18 nov:** tres hechos parecidos (explosivo en cúster en Los Olivos y SMP). No se unieron porque uno no tiene empresa y otro no tiene distrito. **Resuelto el 2026-12-07 (D-18):** era un solo ataque, que queda el 17-nov en SMP.

## P-13 — La publicación en GitHub Pages falló una vez
**Fecha:** 2026-12-05

GitHub envió un correo porque el flujo "Publicar mapa" falló en el paso `deploy-pages`, con el mensaje "Deployment failed, try again later". Fue un error pasajero de GitHub, no del código. Se arregló relanzando el flujo: `gh run rerun <id>`, o "Re-run jobs" en la pestaña Actions. Para ver el error: `gh run list --limit 3` y `gh run view <id> --log-failed`.

## P-14 — Lugares mal leídos en los textos archivados
**Fecha:** 2026-12-07

Con 157 textos nuevos aparecieron lugares cortados o rotos:
- "Calle Antonio" (era Antonio de Zela), "Plaza Dos" (Dos de Mayo), "Avenida Primero" (Primero de Mayo): la regex no aceptaba "de" dentro del nombre. Ahora sí (pero no "y": "Plaza Dos de Mayo y el Callao" son dos lugares).
- "Avenida Izaguirre.Al": punto seguido sin espacio. Ahora se corta.
- "Avenida Los H": 19 textos archivados tienen "\ufffd" en lugar de tildes, porque la página venía en latin-1 y se leyó como UTF-8. `archivar.py` ahora prueba UTF-8 y, si falla, cp1252. Los 19 textos ya guardados no se pueden recuperar sin volver a bajarlos; los nombres con "\ufffd" se descartan.

## P-15 — Google ignora las fechas en consultas largas
**Fecha:** 2026-12-08

- **Problema:** con más de ~14 términos unidos por OR, el RSS de Google Noticias ignora `after:`/`before:` y devuelve las 100 notas más recientes de cualquier fecha.
- **Prueba:** una consulta larga de Lima Noroeste devolvió 100 notas de feb a nov para una ventana de una semana; una corta, 13 notas de la semana correcta.
- **Efecto:** `q1_victima` era larga, así que su histórico nunca bajó notas antiguas. Explica parte de la cobertura baja de antes.
- **Solución:** consultas cortas (D-20) y un aviso automático en `recolectar.py`, que registra la ventana como fallida y no la parte en ventanas más pequeñas.
- **Regla:** ninguna consulta nueva en `params.json` debe pasar de ~14 términos (lo dice `nota_consultas`).

## P-16 — Descartes que borraban el ataque entero
**Fecha:** 2026-12-09

- **Problema:** `hechos_descartados.csv` quita el hecho entero donde está la nota indicada. Si la nota de seguimiento quedó agrupada con su ataque, se borra también el ataque.
- **Casos encontrados:** cuatro ataques reales desaparecían:
  - Vipusa en Puente Piedra (1-abr-2026, pasajera muerta, 18 notas), por "denunció que no contaba con resguardo policial";
  - Vipusa en la Panamericana Norte (5-may-2025), por "Chofer de bus Vipusa exige justicia";
  - un chofer de combi asesinado en el Callao (19-may-2026), por "Extorsionadores elevan amenazas";
  - Translima en Los Olivos (17-jul-2026), por "efectivos de la Policía Nacional comenzaron a acompañar".
- **Solución:** se quitaron esas cuatro filas. `extraer.py` avisa cuando un descarte quita un hecho de 6 notas o más. Si un seguimiento queda dentro de su ataque, no se descarta: se deja ahí o se parte antes (D-21).
- **Otro efecto de agrupar con notas nuevas:** una nota nueva puede hacer de puente entre dos hechos y llevarse notas de un tercero, lo que rompe las uniones y los cortes a mano (avisan con "coincide con 0 hechos"). Se resuelve partiendo el hecho (D-21). Los cortes solo buscan en los hechos que arma la agrupación, no en los que sale de otro corte: si hace falta, se corta antes, en el hecho de origen.

## P-17 — El aviso legal de El Comercio pasaba por empresa, y un apodo también
**Fecha:** 2026-12-19

- **Problema:** los textos de El Comercio empiezan con "Empresa Editora El Comercio. Todos los derechos reservados". Al buscar la empresa en el texto (D-17), dos hechos quedaron con "editora el comercio". Además, el aviso ocupaba parte de los 800 caracteres que se leen.
- **Solución:** `extraer.py` quita ese aviso antes de buscar (`AVISO_LEGAL`).
- **Otro caso:** un titular con el apodo de un chofer entre comillas ("combi '…'") se tomó como empresa. Se corrigió a mano (Liventur). Al revisar hechos nuevos conviene desconfiar de las empresas que salen una sola vez y no cruzan con ninguna ruta.

## P-18 — Errores hallados en la auditoría del 22-dic-2026
**Fecha:** 2026-12-22 · **Estado:** corregidos

**Datos**
- **Asesinatos perdidos.** `queda_muerte=False` de la combi de Etfocam (29-sep-2026) se aplicaba también al chofer asesinado en el Callao el 2-oct, que estaba en el mismo hecho (26 de 38 notas). Un descarte borraba al vigilante de la W (30-jun-2026; se repite P-16). El colectivero del Cercado (16-oct-2026) estaba dentro de otro ataque. Se partieron.
- **De Luxe y Translima** (13 y 14-ago-2025) eran un solo hecho; la nota de La República, que el filtro botaba por decir "paralizan", mostró que son dos.
- **Víctimas mal contadas** y notas botadas por el filtro: ver D-25.
- **Lugar equivocado:** Nominatim devolvía otra vía que comparte una palabra ("José Gá…" → "Malecón José Olaya", a 14 km). Ahora el nombre debe coincidir (`mismo_lugar`). La av. Dos de Mayo del Callao centro no está en Nominatim y se descarta la homónima.
- **`validacion.md`** se generaba antes de acotar las rutas por distrito y mostraba códigos ya descartados. `validar.py` corre ahora después de `cruce_rutas.py`.

**Procesos**
- **Ventanas perdidas:** `--diario` retoma desde la última nota de cualquier consulta; si una consulta fallaba, sus días no se volvían a pedir. Ahora quedan en `data/raw/ventanas_pendientes.json` (solo en disco) y se piden primero en la siguiente corrida, también si se corta con Ctrl+C.
- **Copias de otra noticia:** RPP y Exitosa redirigen notas viejas, y Facebook a su página de acceso; `archivar.py` lo aceptaba. Ahora compara la dirección (`misma_nota`).
- **Dos corridas a la vez** de `archivar.py` se borraban lo guardado: la segunda se detiene con un aviso.
- **Límites de uso:** ante un 429 de Internet Archive espera 5 min y para al tercero seguido; Nominatim para tras 3 fallos y guarda su caché cada 10 consultas.
- Las descargas cortadas ya no pasan por completas, y los fallos de red ("http 0") se reintentan solos.

**Página**
- Santa Anita no tiene polígono (P-11) y la vista por defecto ocultaba los círculos: 13 de sus 14 ataques no se veían. Ahora sale como un círculo con el color de su clase.

## P-19 — Fechas de publicación, falsos heridos y rutas que no se encontraban
**Fecha:** 2026-12-24 · **Estado:** corregidos

- **Fecha:** muchos ataques ocurren de noche y se publican al día siguiente; 25 hechos tenían la fecha de la noticia. Corregidos con el texto en `hechos_unidos.csv`. Los hechos sin texto archivado pueden tener el mismo error de un día.
- **"Sin dejar heridos"** contaba como herido (`hay_lesion`): 1 hecho.
- **"Línea 50" y "línea 505"** se tomaban por la misma empresa (`misma_empresa`): 1 hecho juntaba dos notas ajenas.
- **22 rutas nuevas (1463 a 1494) sin apodo:** "La 50", "El Triángulo" o "La Sol de Oro" no salían al buscarlas. `cruce_rutas.py` toma ahora el apodo de `lineas.csv` si la ruta no está en el Plan Regulador.
- **El "95 % de cobertura" se leía mal:** es 156/164, un cociente de cantidades. No se comparó caso por caso, y las reglas se ajustaron mirando esa cifra. `validacion.md`, la página y los documentos ya lo dicen así.
- **Sin pruebas automáticas:** `make probar` revisa las reglas, las correcciones a mano y la página; corre al final de `make procesar`.
- **Los id `A-0001` cambian** al regenerar: no sirven para citar un hecho. Pendiente.
