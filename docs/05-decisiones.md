# Registro de decisiones

Cada entrada: qué se decidió, qué alternativas había, por qué esta, y qué haría cambiar de opinión.

---

## D-01 — La base de ataques se arma desde noticias
**Fecha:** 2026-11-07 · **Estado:** propuesta, falta visto bueno del autor

No se encontró ninguna base abierta con ataques por línea. Las cifras oficiales están agregadas por zona y el SIDPOL es reservado. Las notas de prensa sí nombran la empresa o línea. Las cifras oficiales sirven para validar la cobertura.

**Alternativas:** solicitud de acceso a la información al Ministerio Público (puede tardar semanas y no garantiza el desglose); ACLED (por confirmar si cubre estos hechos).

**Qué lo cambiaría:** que el Ministerio Público o la ATU entreguen una tabla por línea.

---

## D-02 — Rutas desde OpenStreetMap
**Fecha:** 2026-11-07 · **Estado:** propuesta

Es la única fuente abierta con trazados descargables (672 rutas). Se completa con las resoluciones de la ATU para saber qué empresa opera cada código.

**Qué lo cambiaría:** acceso al GTFS de Plaza Cívica / ATU.

---

## D-03 — Seguir solo si se puede automatizar
**Fecha:** 2026-11-07 · **Estado:** decidido por el autor

Mantener una base a mano es tedioso; el proyecto vale la pena solo si la recolección es automática. La prueba con Google Noticias RSS indica que sí se puede: los titulares traen empresa y distrito, y el histórico se puede recuperar por semanas (ver `04-datos-fuentes.md`, D).

**Qué lo cambiaría:** que el RSS se corte o que la extracción sin IA falle en muchos casos (entonces evaluar IA con costo controlado o abandonar).

**Resultado (2026-11-07):** la automatización funciona: 71% de cobertura frente a las cifras oficiales sin mototaxis (R-01).

---

## D-04 — Comparar solo ataques con víctimas y sin mototaxis
**Fecha:** 2026-11-07 · **Estado:** propuesta

El Ministerio Público cuenta solo ataques con fallecidos o lesionados, e incluye 45 a mototaxis y 5 a taxis. Las consultas de este proyecto buscan buses, combis, cústeres y colectivos, así que la comparación justa es 117 contra 164. Los ataques sin víctimas se guardan igual (columna `con_victimas`).

---

## D-05 — Notas sin distrito ni empresa no forman un hecho propio
**Fecha:** 2026-11-07 · **Estado:** propuesta

Casi siempre son otra versión de un hecho ya contado ("Nuevo atentado contra empresa de transportes en..."). Si no se puede unir a un hecho existente, se descarta. Sin esta regla la base contaba el 163% de lo oficial.

---

## D-06 — La actualización se corre a mano
**Fecha:** 2026-11-07 · **Estado:** decidido por el autor

`make diario` no se programa: el autor lo corre a mano **los fines de semana**. Por eso `--diario` ya no mira solo 3 días: retoma desde la última nota bajada (menos 3 días de margen), sin importar cuánto tiempo haya pasado. Las notas repetidas se descartan.

---

## D-07 — Pedir las fichas técnicas a la ATU por transparencia
**Fecha:** 2026-11-07 · **Estado:** decidido por el autor

Las fichas técnicas del Plan Regulador (recorrido, longitud y flota por ruta) están en un SharePoint de la ATU que pide inicio de sesión, y gob.pe bloquea la página de las copias públicas. Se piden por la Ley 27806 en el formulario SAIP (https://soluciones.atu.gob.pe/saip_portal). También se piden trazados digitales (shapefile/KML/GTFS) y la relación de rutas vigentes. Borrador en `solicitudes/2026-11-ATU-fichas-tecnicas.md`.

**Mientras tanto:** se puede usar OSM para las ~53 rutas que existen (cruce por código antiguo ↔ `old_ref`).

## D-08 — Subir el proyecto a GitHub
**Fecha:** 2026-11-08 · **Estado:** decidido por el autor

Todo el proyecto va a https://github.com/rodrigohermoza/Mapa_ataques_extorsion (rama `main`), con commits con seudónimo y sin coautoría de Claude. El `.gitignore` excluye `.venv`, `__pycache__`, `.DS_Store` y cualquier cargo (`*cargo*.pdf`). Se revisó que `solicitudes/` no tenga datos personales: solo el número de expediente.

**Nombres de víctimas:** el repositorio es público y algunos titulares (`data/raw/noticias.jsonl`, `data/processed/notas_clasificadas.csv`, columna `titular` de `ataques.csv`) nombran a víctimas. El autor decidió dejarlos: son noticias públicas en internet. Los resultados y el mapa siguen siendo por línea, empresa y zona.

## D-09 — Archivar cada noticia (texto local + Internet Archive)
**Fecha:** 2026-11-08 · **Estado:** decidido por el autor

Los medios pueden borrar las notas, y `noticias.jsonl` solo guarda titular, medio, fecha y el enlace de Google Noticias (que redirige al medio). `scripts/archivar.py`:
1. Decodifica el enlace de Google Noticias al enlace real (página del artículo → firma y hora → `batchexecute`).
2. Guarda solo el texto (título, fecha, cuerpo; JSON-LD `articleBody` o los `<p>`) en `data/raw/articulos/<id>.json`. **Fuera de git**: los textos tienen derechos de autor y el repositorio es público.
3. Pide una copia a Internet Archive (Save Page Now) o usa la que ya exista; el enlace queda en el registro público `data/raw/archivo.jsonl`.

Prueba con 10 notas de distintos medios (2026-11-08): enlace real 10/10, texto 6/10 → 7/10 tras mejorar la extracción, Wayback 9/10, ~5 KB por texto. Sin texto: Facebook (videos), La República (se arma con JavaScript), Perú 21 (403). Para esos queda la copia de Wayback.

Wayback es lento (~30-50 s por nota → ~20 h para todo el histórico), así que va aparte: `make wayback`, que se puede cortar y retomar.

## D-10 — Cómo contar un ataque con varias rutas candidatas
**Fecha:** 2026-11-28 · **Estado:** decidido por el autor

Muchas noticias solo nombran a la empresa, que opera varias rutas; el ataque queda con varias rutas candidatas (hasta 9). Contarlo entero en cada una inflaría a las empresas con muchas rutas. Regla (`scripts/cruce_rutas.py`):
- **Ponderado:** un ataque con *n* rutas candidatas suma 1/*n* a cada una. La suma total es igual al número de ataques con código.
- **Posibles:** número de ataques en los que la ruta es candidata (cota superior).
- **Seguros:** ataques con una sola ruta candidata (cota inferior).
- Por empresa (RUC) se suma el peso de sus rutas; si las candidatas son de varias empresas (53 ataques), el ataque se reparte entre ellas.

Además: el GeoJSON simplificado y los datos públicos de la ATU van a git (`data/raw/atu/`); el `.xlsx` no, porque sus metadatos traen nombres de funcionarios: va su contenido en CSV.

## D-11 — Ningún dato personal del autor en lo público
**Fecha:** 2026-11-28 · **Estado:** decidido por el autor

- Commits con el seudónimo **Mapa-crimen** y el correo privado de GitHub (`…@users.noreply.github.com`), configurados solo en este repositorio (`git config user.name/user.email`).
- En los documentos: "el autor", sin nombre. Sin número de expediente, de carta ni de memorando. La carta, el memorando y los cargos quedan fuera de git (`data/ATU/`, Descargas).
- El historial con nombre y correo reales se eliminó borrando y recreando el repositorio en GitHub (así GitHub no guarda los commits viejos).
- El usuario de GitHub sigue en la dirección del repositorio y del mapa; se puede mover a una cuenta u organización neutra más adelante.

## D-12 — Ubicar los ataques con dos niveles de precisión
**Fecha:** 2026-11-28 · **Estado:** decidido por el autor (aprobó bajar los límites distritales, usar Nominatim y correr `make archivar` antes)

- **Lugar (aproximado):** vía o lugar nombrado en el titular o en el inicio del texto archivado (avenida, jirón, paradero, óvalo, mercado, AA. HH.…), geocodificado con Nominatim (OpenStreetMap; 1 consulta/s; solo se envía el lugar y el distrito). Se acepta solo si cae dentro del distrito del ataque y, si el ataque tiene rutas candidatas, a ≤1 km de alguna. Sin distrito, solo a ≤500 m de una ruta candidata. Para una avenida el punto es un tramo dentro del distrito: error de hasta ~1-2 km. Se descartan vías de muchos km sin más detalle (Panamericana, Carretera Central, Vía Expresa, Ramiro Prialé).
- **Distrito:** si no hay lugar, el ataque va al centro del distrito y en el mapa se dibuja como círculo agregado, nunca como punto exacto.
- Caché de consultas en `data/processed/geocache.json` (va a git): cada lugar se consulta una vez.
- En el mapa no se muestran titulares (pueden nombrar a víctimas); sí fecha, distrito, rol, empresa, lugar y enlaces a las notas.

## D-13 — Rutas: acotar por distrito y proponer para ataques sin código
**Fecha:** 2026-12-05 · **Estado:** decidido por el autor (pidió hacer los pendientes c y d)

- **Acotar por distrito** (`cruce_rutas.py`): si un ataque tiene varias rutas candidatas (p. ej. "La 41" → 4 códigos) y un distrito, se quedan solo las rutas cuyo trazado entra en ese distrito, si alguna entra. Esto cambia el reparto 1/n de D-10 (57 ataques acotados el 2026-12-05). Se marca `+distrito` en `cruce_ruta` y se reescribe `ataques.csv` para que el mapa use lo mismo. Las rutas retiradas no tienen trazado, así que salen cuando otra candidata sí pasa por el distrito.
- **Proponer rutas** (`proponer_rutas.py`) para ataques **sin** código. Se usan tres pistas, siempre dentro del distrito del ataque:
  - las rutas a ≤300 m del lugar ubicado;
  - las vías nombradas en la nota que aparecen en la ficha técnica de la ruta;
  - el nombre de la empresa dentro de la razón social oficial.
  Las pistas se cruzan entre sí. La confianza depende de cuántas rutas quedan: alta (≤2), media (3–5), baja (6–10). Con más de 10 rutas no se propone ninguna.
- Las propuestas **no se cuentan** en el reparto ni en los rankings. Solo se muestran en el detalle del mapa ("Rutas posibles (propuesta…; no se cuenta)") y en `results/rutas_propuestas.md`, para revisarlas a mano.

## D-14 — Buses interprovinciales fuera del mapa
**Fecha:** 2026-12-05 · **Estado:** criterio de Claude a partir del objetivo (transporte urbano); el autor puede revertirlo

- Los ataques a empresas interprovinciales (Z Buss, Perú Bus, HRE Express, El Dorado, Civa, Cruz del Sur…) y los titulares con "interprovincial", "agencia de viajes" o "terminal terrestre" se marcan con `ambito=interprovincial` en `ataques.csv` (12 hechos el 2026-12-05).
- Se quedan en `ataques.csv` y en la validación frente al Ministerio Público. No aparecen en el mapa ni en las propuestas de ruta, porque no corresponden a rutas de la ATU.
- La lista está en `INTERPROVINCIAL` (`scripts/extraer.py`).

## D-15 — Distritos coloreados, tendencia y comparación de años en el mapa
**Fecha:** 2026-12-05 · **Estado:** pedido por el autor (opción "e")

- **Distritos** (selector en el panel):
  - **Color según los ataques del periodo** (por defecto): una escala naranja de un solo tono, con 5 clases por cuantiles que se recalculan con cada periodo. En este modo los círculos por distrito no se dibujan, porque dirían lo mismo; los puntos con lugar llevan un anillo para verse sobre el color.
  - **Cambio entre años**: ataques del último año menos los del año anterior, en los mismos meses completos (hoy ene–nov). Escala divergente azul (bajó) – gris (igual) – rojo (subió). El punto de corte para el tono fuerte es un tercio de la mayor diferencia, con mínimo 2. En este modo no se dibujan las rutas, porque el azul de las rutas se confundiría con el azul de "bajó".
  - **Solo límites** u **Ocultar**.
  - Al tocar un distrito se ven sus ataques del periodo. Santa Anita y La Punta no tienen polígono (P-11), así que no se colorean.
- **Tendencia:** sobre el histograma, una línea con el promedio móvil de 3 meses (solo meses completos). Debajo, los últimos 3 meses completos frente a los 3 anteriores.
- **Comparar años:** una tabla por año (ataques, con muerte y promedio por mes completo) y la comparación de los mismos meses entre los dos últimos años.
- Aviso en el mapa: más ataques en las noticias también puede ser más cobertura de la prensa.
- Técnico: distritos, rutas y puntos van en **un solo lienzo** (canvas). Con un lienzo por capa, el de arriba recibía todos los clics. El orden de dibujo lo fija `actualizar()`.

## D-16 — Rutas asignadas a mano tras leer las notas
**Fecha:** 2026-12-07 · **Estado:** aprobado por el autor

Las propuestas automáticas de `proponer_rutas.py` (D-13) se revisaron contra el texto de las notas:
- **Confirmadas** (la nota nombra la empresa o la línea), que pasan a `codigos_ruta` con `cruce_ruta = revisado` y **sí entran al reparto por ruta (D-10)**:
  - 7-jun, Callao: Mariscal Ramón Castilla → **1135**. La propuesta automática era la 1269, de otra empresa.
  - 17-jun, Chorrillos: Unidad de Villa → **1483**.
  - 19-nov, SJM, óvalo Cocharcas: "ruta D" → **1119**. Corregido en D-18: candidatas 1119 y 1301.
- **Descartadas** (`cruce_ruta = propuesta descartada`, no se vuelven a proponer):
  - 16-oct, Huachipa → 1100: la vía venía de otro ataque citado en la misma nota.
  - 29-oct, Callao, empresa "JD" → 1481: es de otra empresa.
  - 8-nov, SJM, "Línea A2" → 1468: no encaja.
- Archivo: `data/manual/rutas_revisadas.csv`. Columnas: fecha, distrito, trozo de un titular, código, empresa y motivo. Va por titular y no por id, porque los id `A-xxxx` cambian al reagrupar hechos. `extraer.py` lo aplica en cada `make procesar` y avisa si una fila no coincide con exactamente un hecho.
- Lección: "confianza alta" (≤2 rutas) no basta. Una sola pista geográfica, o una vía que viene de otro hecho citado en la nota, da propuestas equivocadas. En 4 casos la empresa estaba en el texto archivado y no en el titular. Buscar la empresa también en el texto queda pendiente.
- Posible duplicado: el 19-nov en SJM (óvalo Cocharcas) y el 19-nov en VES (Av. Pastor Sevilla, cerca del óvalo Cocharcas) parecen el mismo cobrador de la "ruta D". El óvalo está en el límite de los dos distritos. Falta confirmarlo.

## D-17 — Empresa sacada del texto archivado
**Fecha:** 2026-12-07 · **Estado:** aprobado por el autor

- Si ningún titular del hecho nombra la empresa, `extraer.py` la busca en los primeros 800 caracteres del texto archivado de sus notas. Más abajo, las notas suelen citar otros ataques. Solo usa los patrones fuertes: nombre entre comillas con contexto, "empresa X", "línea X" y "ruta X". Si las notas no coinciden, gana la empresa más repetida.
- Se hace **después de agrupar**, para no cambiar qué notas forman cada hecho.
- Nueva columna `empresa_fuente` en `ataques.csv`: titular / texto / a mano (D-16).
- Resultado: 12 hechos más con empresa (63 % → 66 %), todos revisados a mano y correctos:
  - Nor Lima, Colonial, ETMOSA, Real Star, Etcipsa, Etsajosa, Translima y San Genaro: cruzan con una ruta;
  - Planeta y Los Urbanitos: no cruzan con ninguna ruta;
  - El Dorado: es interprovincial y sale del mapa (D-14).
- Ataques sin código: 158 → 149. La propuesta automática para el de San Genaro (25-nov, SJM) era 1387/1392/1410, pero la empresa da la 1092. Es otra muestra de que las propuestas geográficas fallan.
- Efecto en el mapa: dos ataques perdieron su lugar aproximado y quedaron en el centro del distrito, porque el lugar cae a más de 1 km de la ruta de la empresa (regla de D-12):
  - Colonial: Calle Ricardo Palma, Callao;
  - ETMOSA: Jirón Colina, Callao.

## D-18 — Hechos duplicados unidos a mano
**Fecha:** 2026-12-07 · **Estado:** aprobado por el autor

La agrupación automática no une notas que no comparten distrito ni empresa. Tras leer las notas se unieron dos casos:
- **Translima, 17-nov** (antes 3 hechos: Los Olivos, sin distrito y SMP del 18-nov). Explosivo en una cúster de Translima en el cruce de Canta Callao con Carlos Izaguirre, en el límite de Los Olivos y SMP, el martes 17-nov. Queda como 17-nov en San Martín de Porres, porque dos de las tres notas dicen SMP. Resuelve P-12.5.
- **Óvalo Cocharcas, 19-nov** (antes 2 hechos: SJM y VES). Mismo cobrador (mismo nombre y edad en las notas), en la Av. Pastor Sevilla cerca del óvalo, en el límite de los dos distritos. Queda en San Juan de Miraflores.
- **Corrección de D-16:** para el ataque de Cocharcas, Infobae dice que la "ruta D" conecta SJM con el Callao. La 1119 ("La D") va de VES a Miraflores, mientras que la **1301** (El Mirador, la misma empresa de la D-2) va de SJM al Callao y arranca en la Av. Pastor Sevilla. Quedan **1119 y 1301** como candidatas, medio ataque cada una en el reparto (D-10).
- Archivo: `data/manual/hechos_unidos.csv`. Cada fila es un hecho (fecha ±1 día y trozo de un titular). Las filas con el mismo `grupo` se unen, con la fecha y el distrito de `queda_fecha`/`queda_distrito`. `extraer.py` lo aplica justo después de agrupar y avisa si una fila no coincide con exactamente un hecho.
- Resultado: 356 → **353 hechos**; 340 en el mapa (13 interprovinciales fuera).

## D-19 — Curaduría tras la auditoría con agentes
**Fecha:** 2026-12-08 · **Estado:** aplicado (pedido del autor: "utiliza algunos agentes de Sonnet para verificar")

Siete agentes Sonnet de solo lectura revisaron el código, las rutas, las ubicaciones y los hechos (`docs/08-agentes.md`). Cada propuesta se verificó contra las notas antes de aplicarla. Las dudosas sin respaldo claro se dejaron como estaban.

**Cambios en el código (`extraer.py`, `lineas.py`, `ubicar.py`, `cruce_rutas.py`):**
- Filtros:
  - "Panamericana Norte/Sur", "PNP" y "alcalde" ya no descartan ataques.
  - "Av. Canta Callao" y similares ya no se leen como distrito.
  - Paros, suspensiones del servicio, el Metro de Lima y peleas de barras ya no cuentan como ataques.
  - Se reconocen más ataques (quema, granada, molotov, "abren fuego") y más muertes ("pierde la vida", "dan muerte"). "Intentaron asesinar" no cuenta como muerte.
  - En hechos de muchas notas, la muerte necesita al menos 1 de cada 4 notas.
- Empresa:
  - Ya no se inventan líneas a partir de horas o fechas ("la 10 de la noche").
  - "Línea 10" ya no arrastra las rutas 101–108.
  - Se acepta "línea A" y "10 E".
  - "Cruz del Sur" ya no se confunde con "Cruz del Centro".
  - "Falso pasajero" no cuenta como pasajero víctima.
  - Ningún nombre de persona se toma como empresa ni como lugar (`cortar_persona`).
- Agrupación:
  - Se unen las variantes de una misma empresa ("Etupsa 73" = "Línea 73"). Antes la agrupación se quedaba con el primer hecho que encontraba; ahora escoge el más parecido.
  - Un hecho sin empresa se une al único hecho del mismo distrito con empresa (±1 día).
  - **Tope de duración:** una nota solo se une a un hecho si cae a ≤4 días de su primera nota (≤7 si coincide la empresa). Sin el tope, notas de días seguidos encadenaban ataques distintos; en el Callao, cuatro ataques de agosto quedaban en un solo hecho. Se probó un tope de 2 días: separaba coberturas de varios días del mismo ataque, así que se descartó.
- Rutas: un cruce "aproximado" cuyas rutas no pasan por el distrito del ataque se descarta (p. ej. Etmosa → 1107).

**Correcciones a mano (`data/manual/`):**
- Nuevo `hechos_descartados.csv` (fecha ±1 día, trozo del titular, motivo): 47 hechos que no son ataques nuevos. Son seguimientos, capturas, paros, cifras, hechos fuera de Lima, vehículos que no son transporte público y piedrazos.
- `hechos_unidos.csv`: 42 uniones más de duplicados y 5 correcciones sueltas (fecha, distrito o muerte de un solo hecho). Ahora acepta:
  - un grupo de **una sola fila**, que solo corrige la fecha o el distrito de ese hecho;
  - la columna **`queda_muerte`**, que fija si hubo muerte cuando el conteo de notas se equivoca.
  - la columna **`queda_empresa`** (agregada el 2026-12-09), que fija la empresa cuando las notas no coinciden; gana sobre la del titular.
- Propuesta no aplicada: un agente sugirió poner en VES el cobrador del óvalo Cocharcas (19-nov). Queda en SJM, como decidió el autor en D-18.

**Resultado** (con el histórico completo de las consultas nuevas, D-20):
- 4 914 notas → **341 hechos** (14 interprovinciales) y 327 en el mapa.
- Cobertura frente al Ministerio Público: **66 %**; **sin mototaxis ni taxis: 87 %** (antes, 71 %).
- 65 % con empresa (78 % de ellos con código de ruta); 95 % con distrito.

## D-20 — Consultas cortas y por zona (Lima Este y Noroeste)
**Fecha:** 2026-12-08 · **Estado:** aplicado

- `q1_victima` se partió en dos consultas cortas, `q1a_victima` y `q1b_victima`, porque Google ignoraba sus fechas (P-15).
- Cuatro consultas nuevas, con el mismo verbo de ataque más los nombres de distritos:
  - `q4a_este`: SJL, Ate, Santa Anita y El Agustino.
  - `q4b_este`: Huachipa, Chosica, La Molina y Chaclacayo.
  - `q5a_noroeste`: Comas, Carabayllo, Puente Piedra y Ancón.
  - `q5b_noroeste`: SMP, Los Olivos, Independencia y Ventanilla.
- Cada consulta tiene menos de ~14 términos con OR.
- Histórico desde ago-2024 con `recolectar.py --solo` (opción nueva), varias horas en segundo plano: 2 400 → 4 914 notas.
- `recolectar.py` avisa ("AVISO … P-15") si más de la mitad de las notas de una ventana caen fuera de las fechas pedidas. En este histórico no avisó ninguna vez.
- Hechos en el mapa: Lima Este pasó de 40 a 48 y Lima Noroeste de 97 a 117, ya sin duplicados.

## D-21 — Partir a mano los hechos que mezclan dos ataques
**Fecha:** 2026-12-08 · **Estado:** aplicado

- Nuevo `data/manual/hechos_partidos.csv`. Cada fila es un corte:
  - el hecho de origen se reconoce como en los otros archivos (fecha ±1 día y trozo de un titular);
  - se sacan sus notas con fecha desde `mover_desde` y/o cuyo titular contiene un trozo de `mover_contiene` (separados por " | ");
  - con ellas se forma un hecho nuevo, con `queda_fecha`, `queda_distrito` y `queda_empresa` si se dan.
- El corte va **antes** de las uniones y los descartes. Así el hecho nuevo se puede unir a otro (`hechos_unidos.csv`) o descartar (`hechos_descartados.csv`). El hecho de origen recalcula su fecha, empresa y distrito con las notas que le quedan.
- Casos aplicados (7 cortes, de `docs/07-pendientes.md`):
  - Vipusa, Ancón: 10-sep y 12-sep-2024 son dos ataques. El segundo se une con el bus "Anconero".
  - Av. Colonial, Callao, 1-oct-2025: la nota de los obreros de la Línea 2 del Metro se separa y se descarta. Le daba al ataque la empresa "línea 2".
  - Vipusa SJM, 1-oct-2025: el chofer asesinado el 5-oct era de El Triángulo. Esas notas pasan a ese hecho, y el de Vipusa deja de contar una muerte.
  - Santa Catalina VES (11-mar-2026) y el bus de Sol de Oro quemado en VES (12-mar).
  - Mariscal Castilla, Callao (13-mar-2026) y la combi de la Av. Argentina frente a Minka (17-mar).
  - Callao, combi Lima–Callao (9-ago-2026) y la combi del óvalo La Perla (11-12 ago).
  - Etmosa, Callao (19-ago-2026): la nota de Vipusa del 18-ago le adelantaba la fecha; se separa y se descarta.
- Uniones nuevas:
  - la nota de Huáscar y la línea 57 pasa a la 57, no a Santa Catalina (se corrigió la unión del 24-sep-2025);
  - el cúster de La Perla del 14-ago con la nota suelta del 15-ago.
- Descartes nuevos:
  - un resumen de varios crímenes (19-mar-2026);
  - tres "dudosos" que no son transporte público: Barrios Altos (7-nov), una camioneta particular según el texto archivado; SJL (25-abr) y San Miguel (30-abr), cuyas notas no dicen bus, combi, colectivo ni empresa.
- El policía que resguardaba el patio de El Rápido (4-dic-2026) se deja, con los demás ataques a locales, hasta que el autor decida si van aparte.
- Resultado: 343 → **340 hechos** (326 en el mapa). Cobertura sin mototaxis ni taxis: 87 % → **84 %**. Baja porque salen casos que no eran ataques al transporte o que contaban una muerte de otro hecho.

## D-22 — Ataques a locales, patios, paraderos y su vigilancia: marcados aparte
**Fecha:** 2026-12-08 · **Estado:** aplicado (lo eligió el autor)

- Nueva columna **`blanco`** en `ataques.csv` y `ataques_ubicados.csv`:
  - `unidad`: el ataque fue contra un bus, combi o colectivo en ruta, o contra su chofer, cobrador o pasajeros;
  - `local`: el ataque fue contra una instalación de la empresa (local, oficina, agencia, terminal, patio de maniobras, cochera, paradero inicial) o contra quien la vigilaba.
- Se marca a mano en `data/manual/hechos_blanco.csv` (fecha ±1 día, trozo del titular, blanco, motivo). Un filtro de palabras daba demasiados falsos positivos: "bus baleado en su paradero" es un ataque a la unidad.
- **13 ataques marcados como `local`.** Tres son de empresas interprovinciales (Z Buss y HRE Express) y no salen en el mapa.
- Los ataques a locales **siguen contando** en la base, la validación y los rankings. `results/validacion.md` dice cuántos son.
- En el mapa:
  - casilla "Incluir ataques a locales, patios, paraderos y su vigilancia", marcada por defecto; al quitarla, salen del periodo, del histograma y del color de rutas y distritos;
  - borde punteado en el punto cuando todos los ataques de ese lugar son de este tipo;
  - la etiqueta "contra un local, patio o paradero" en el detalle del ataque.
- Al revisar salieron dos hechos mezclados más, que se partieron (D-21):
  - la cochera de El Rápido (18-nov-2025) estaba dentro del ataque a San Germán;
  - la agencia de Z Bus (10-jun-2026) estaba dentro del asesinato del chofer de Etupsa (6-jun).
- Se quitó la fila `zbus-granada-6jun26` de `hechos_unidos.csv`: le quitaba la muerte al chofer de Etupsa.

## D-23 — Colectiveros, titulares "así fue" y dos consultas nuevas
**Fecha:** 2026-12-09 · **Estado:** aplicado (lo aprobó el autor)

- **Filtro** (`extraer.py`):
  - "colectivero(s)" y "colectivos" cuentan como transporte. "Colectivo" ya contaba, y el Ministerio Público incluye 36 ataques a colectivos (minivan y auto) entre sus 164 comparables (D-04).
  - "así fue" y "cámaras captan" ya no descartan una nota: suelen ser el titular del propio ataque (Vipusa en Puente Piedra, 1-abr-2026). "Videos del", "audios" y "revelan" se quedan, porque casi siempre son seguimientos.
- **Consultas nuevas** (`params.json`; histórico desde ago-2024 el 9-dic-2026, 313 notas nuevas):
  - `q1c_colectivero`: colectivero o "taxi colectivo" con verbos de ataque, en Lima o Callao;
  - `q5c_noroeste`: Santa Rosa, Mi Perú, Ventanilla y Ancón, que ninguna consulta nombraba.
- **`hechos_unidos.csv`:** columnas opcionales `queda_empresa` y `queda_victimas` (fija si hubo muertos o heridos cuando los titulares no lo dicen). Si `queda_muerte` es False y no hay `queda_victimas`, el hecho solo cuenta "con víctimas" cuando una nota habla de heridos.
- **Correcciones a mano tras el cambio:** 4 descartes que borraban ataques (P-16); 9 cortes (molotov de Vipusa en Santa Anita, colectiveros de SJL del 29-may y 24-jun-2025, Etusa 30-may-2025, taxi colectivo del Callao 16-jul-2026, av. Colonial 20-jul, av. Faucett 13-ago, La Perla 15-ago, San Miguel 30-nov-2026); 7 uniones; 3 descartes (Santa Rosa de El Oro en Ecuador, un taxista y un secuestro por falsos colectiveros).
- **Dudas resueltas por el autor:** Carabayllo 23-oct-2024 cuenta con víctimas (herido); el Rímac 30-may / 1-jun-2026 son dos hechos; el Callao 7-jul-2025 y el colectivo del Callao 12-ago-2026 se quedan como están.
- **Resultado:** 342 → **365 hechos** (351 en el mapa). Cobertura sin mototaxis ni taxis: 84 % → **94 %** (154/164). Lima Noroeste fiscal 4 → 8 de 18; Lima Este 29 → 33 de 43; Lima Centro 13 → 18 de 21.

## D-24 — Revisión de todos los hechos con agentes y correcciones a mano
**Fecha:** 2026-12-18 · **Estado:** aplicado (el autor pidió seguir con los pendientes y usar agentes)

- Tres agentes Haiku leyeron los titulares de los 365 hechos en 9 lotes y propusieron errores. Cada propuesta se comprobó contra los titulares, los textos archivados y las notas vecinas antes de tocar `data/manual/`; varias se rechazaron (por ejemplo, "Injertos del Rímac" es una banda, no una empresa). La tubería sigue sin IA.
- **Fuera de Lima y Callao, descartados:** Ecuador (Cooperativa Zaracay, 8-jul-2025), Ciudad de México (Sara Bustani, 16-abr-2026), Guatemala ("bulevar Los Olivos, zona 18", 22-oct-2026) y Jicamarca, en Huarochirí (Cinco Estrellas, 18-ene-2026; El Mandarino, 17-nov-2026, que además estaba dos veces). El filtro ya quita Jicamarca, pero esos titulares no la nombraban.
- **No eran ataques al transporte urbano, separados y descartados:** la balacera policial del jirón Chota (26-mar-2026), la agresión de huelguistas del 26-sep-2024, el bus interprovincial de Huaycán (15-ene-2025) y el auto particular de la av. Naciones Unidas (25-oct-2026).
- **Ataques que estaban escondidos dentro de otro hecho:** Etusa (26-sep-2024, local), Santa Catalina con dinamita (8-jul-2025), el colectivero de la av. Colonial (29-oct-2026) y el chofer de combi asesinado en Comas (15-nov-2026).
- **Duplicados unidos:** combi Lima–Callao (9-ago-2026), Los Azulitos (17-feb y 24-feb-2026), Translima (13-ago-2025), El Rápido / "La F" (28-oct-2026) y Urbanitos / Los Pitufitos (14-oct-2026).
- **Notas pasadas a su hecho:** Línea 23 de Santa Catalina (24-sep-2025), Línea 41 (7-ene-2026), Pesqueros (10-feb-2026) y Nueva América (4-jun-2026).
- **Empresa o distrito completados** en 10 hechos, y el explosivo del paradero de Carabayllo (14-ene-2026) marcado como local.
- **Decisiones del autor (2026-12-18):** El Rápido y JC Bus (SMP, 14 y 15-feb-2026) quedan como dos hechos; el conductor de la av. Canta (Callao, 19-jul-2025) se descarta; Vipusa en SJM (1 y 2-oct-2025) queda como un hecho.
- **Resultado:** 365 → **356 hechos** (341 urbanos en el mapa). Cobertura sin mototaxis ni taxis: 94 % → **92 %** (151/164): baja porque algunos casos contaban de más.

## D-25 — Qué cuenta como víctima, y rediseño de la página
**Fecha:** 2026-12-22 · **Estado:** aplicado y publicado (el autor lo pidió y aprobó la publicación)

- **Víctimas** (`hay_lesion` en `extraer.py`): un vehículo no es una víctima. "Bus baleado" ya no cuenta como herido; "chofer baleado" y "balean a chofer" sí, salvo que un titular diga que salió ileso. Solo la primera regla bajaba la cobertura a 88 %; con las dos y las notas recuperadas queda en 95 %.
- **Paros y vigilantes:** una nota que nombra un paro o a un vigilante se acepta si el titular dice claramente que hubo un ataque ("balean", "asesinan", "matan"…).
- **Todas las notas:** `ataques.csv` guarda todas las direcciones de cada hecho (antes 5), para ubicarlo y archivarlo mejor. El mapa sigue mostrando 3.
- **Página** (`scripts/mapa_plantilla.html`, separada de `mapa.py`):
  - el buscador va primero y encuentra rutas, apodos, empresas y distritos;
  - el mapa muestra una sola variable a la vez; antes mezclaba distritos, rutas y puntos;
  - los puntos van en negro o blanco para que se lean sobre el color del distrito;
  - las opciones avanzadas y el método quedan plegados, y "repartidos 1/n" se explica con palabras;
  - los enlaces dicen el medio en vez de "nota 1".
- **Se quitó:** "solo límites" y "ocultar" distritos, los círculos por distrito (salvo Santa Anita y La Punta, sin polígono), la línea de promedio de 3 meses del histograma (la cifra sigue en Evolución), el RUC en el detalle y el borde punteado de los ataques a locales (ahora lo dice el detalle).
- La página no enlaza al repositorio: la dirección de GitHub lleva datos del autor (D-11).

## D-26 — Página pensada para quien entra por primera vez
**Fecha:** 2026-12-24 · **Estado:** aplicado y publicado (el autor lo pidió y aprobó la publicación)

- **Orden:** qué es esto y tres cifras (ataques, con muerte, últimos 30 días) → "¿Pasó en tu distrito o en tu línea?" → gráfico por mes con la conclusión en el título → dónde ocurren (lista y mapa) → lista de ataques → "¿Cómo sabemos esto?".
- **Una ficha por distrito, ruta y empresa**, con dirección propia (`#distrito-comas`, `#ruta-1185`): se puede compartir y el botón de atrás funciona. Siempre cuenta todo el tiempo.
- **Mapa:** el número va escrito sobre el distrito. En pantallas táctiles queda fijo hasta que se pide moverlo, para no atrapar el dedo. Los puntos salen solo en las fichas.
- **Señal de respaldo:** cada ataque dice cuántos medios lo publicaron y enlaza la copia de Internet Archive si existe. No se usa la palabra "verificado": varios medios pueden repetir una sola fuente. Facebook va al final.
- **Cuando no hay datos** dice "no encontramos noticias", no "no hubo ataques".
- **Empresas:** se presentan como las atacadas, y se avisa que las más grandes aparecen más.
- **Se quitó de la página** (sigue en los CSV): el selector de reparto 1/n, posibles o seguros (D-10; el color de las rutas sigue usando 1/n), los decimales, las rutas sin ataques, el avance ▶ (D-15), las listas "desde/hasta" (ahora se toca un mes) y la casilla para excluir locales (D-22; ahora es un filtro de la lista).
- Referencias: Gun Violence Archive (cifras y fecha de corte), Mass Shooting Tracker (definir qué cuenta), Our World in Data (titulares que responden), CrimeMapping (buscar primero), Nielsen Norman Group (lista antes que mapa en el celular; máximo dos niveles).

## D-27 — Canales directos de cinco medios
**Fecha:** 2026-12-24 · **Estado:** aprobado por el autor

- Andina, Infobae Perú, La República (Sociedad), Trome (RSS) y Exitosa (sitemap de noticias). Lista en `canales` de `params.json`. Los cinco lo permiten en su `robots.txt`.
- **Ventaja:** traen el enlace real; el texto se archiva sin pasar por Google, que corta tras pocas notas. `archivar.py` las procesa primero.
- **Límite:** solo guardan lo reciente (el 24-dic: Andina 3 h, Infobae 7 h, Trome 1 día, La República 2 y Exitosa 3). Con `make diario` solo los fines de semana se pierde casi toda la semana: **`make directo` entre semana** lo evita; el autor lo corre a mano, sin programarlo. Google sigue siendo la fuente completa.
- Solo se guardan los titulares que nombran transporte y ataque. La misma nota (medio y titular) no entra dos veces.
- **No cuentan para "la última nota bajada"**: si contaran, `--diario` se saltaría en Google los días ya vistos en estos canales. La página lo dice aparte ("en algunos medios, hasta el…").
