# Pendientes

## Preguntas para el autor
1. **Periodo:** ¿ago-2024 en adelante (coincide con el Ministerio Público) o desde antes?
2. **Alcance:** ¿solo Lima y Callao? ¿Incluir combis/custers informales o solo líneas formales?
3. ~~Recopilación~~ → automática con Google Noticias RSS + reglas (D-03). Hecho el 2026-11-07.
6. ~~¿Programar `make diario`?~~ → El autor lo corre a mano los fines de semana (D-06).
4. **Solicitud de acceso a la información:** ¿quieres pedir al Ministerio Público la tabla por empresa/línea y a la ATU el GTFS? (lo envías tú; yo preparo el texto).
5. ~~¿Repositorio en GitHub público o privado?~~ → público, titulares incluidos (D-08).

## Tareas
- [x] Boletines del Ministerio Público revisados: sin desglose por línea (2026-11-07).
- [ ] Revisar en el navegador: datosabiertos.gob.pe, Datacrim (INEI), presentaciones de MININTER al Congreso (una dio 404).
- [ ] Probar ACLED (registro gratis) para ver si codifica estos ataques.
- [x] Recolector, extractor y validación (R-01: 71% de cobertura, 63% con empresa).
- [ ] Tabla de empresas revisada (sinónimos, ¿"El Chino" = "Los Chinos"?).
- [x] Mejorar cobertura de Lima Este y Noroeste (2026-12-08, D-20): 4 consultas por zona; Este 40 → 48, Noroeste 97 → 117.
- [ ] Medir tamaño de la descarga de rutas OSM y pedir aprobación.
- [ ] Tabla código ATU ↔ empresa ↔ nombre popular.
- [x] Solicitud a la ATU enviada: exp. [n.° reservado] (2026-11-07).
- [ ] Revisar la Bandeja de Observados del SAIP hasta el 11-nov (subsanación en 2 días hábiles).
- [x] ~~23-nov-2026: vence el plazo de la ATU.~~ Respondió el 24-nov; no hace falta apelar. Si no hay respuesta: apelar ante el Tribunal de Transparencia desde el 24-nov (hasta ~16-dic). Borrador listo: `solicitudes/2026-11-ATU-apelacion.md`.
- [x] Procesar la respuesta de la ATU (2026-11-28): GeoJSON, rutas oficiales, fichas y cruce con ataques (`results/rutas_atu.md`).
- [x] Primer mapa: rutas coloreadas por ataques ponderados (D-10) → `results/mapa.html` (2026-11-28).
- [x] Mapa publicado en GitHub Pages (2026-11-28): https://rodrigohermoza.github.io/Mapa_ataques_extorsion/. Flujo de Actions que solo sube `results/mapa.html` como `index.html`.
- [x] Ubicar ataques (lugar aproximado o distrito) y filtro por fecha en el mapa (2026-11-28, D-12).
- [x] Archivar más textos pese al límite de Google (2026-12-05, P-12): `make archivar-largo` espera y reintenta solo, hasta 12 h. Los enlaces de Google están cifrados; no hay forma de evitar a Google.
- [x] Revisión de lugares y cruces (2026-12-05, P-12): "Paradero de Comas" descartado, empresas mal extraídas corregidas, candidatas acotadas por distrito (D-13), interprovinciales fuera del mapa (D-14).
- [x] Translima 17-18 nov: un solo ataque (2026-12-07, D-18).
- [x] Revisar las propuestas de confianza alta y media (2026-12-07, D-16): 3 confirmadas a `codigos_ruta`, 3 descartadas (`data/manual/rutas_revisadas.csv`).
- [x] Buscar la empresa también en el texto archivado (2026-12-07, D-17): 12 hechos más con empresa.
- [x] Óvalo Cocharcas 19-nov: SJM y VES eran el mismo hecho (2026-12-07, D-18).
- [x] Proponer rutas a los ataques sin código (2026-12-05, D-13): `proponer_rutas.py`. De 161, 10 tienen propuesta (3 de confianza alta); 134 no tienen ninguna pista además del distrito. Mejorará conforme se archiven textos.
- [ ] Opcional: pedir a la ATU la ficha correcta de la ruta 1030 (P-09).
- [ ] Archivar el texto de todas las notas (`make archivar-largo`, D-09): 342 textos de 5 621 notas al 24-dic-2026; Google frena cada ~200 notas (P-08, P-12). Volver a correr dejando pasar unas horas (~6 h con pausa de 8 s; se puede cortar y retomar).
- [ ] Copias en Internet Archive (por partes de 100, ~50 min cada una: `python3 -I scripts/archivar.py --wayback --primero-ataques --limite 100 > data/raw/wayback_parteN.log 2>&1` en segundo plano). Parte 7 cerrada el 22-dic-2026: 491 de 590 notas con enlace real tienen copia. Quedan 99 para la parte 8 (el autor pidió no lanzarla todavía): 54 sin pasar por Wayback y 45 por reintentar, 9 de ellas porque redirigen a otra noticia (P-18). Correrla con la Mac enchufada y la tapa abierta. Los errores 520 de Internet Archive se reintentan solos en la siguiente parte.
- [x] Texto de La República: el 24-dic-2026 ya se pudo leer (ver el final de este archivo).
- [ ] Opcional: trazados de OSM para las ~53 rutas que existen.
- [x] Mapa: distritos coloreados, cambio entre años, tendencia de 3 meses y tabla por año (2026-12-05, D-15).
- [ ] Opcional: ataques por habitante (población por distrito del INEI; pedir aprobación para la descarga).

## Tras la auditoría de agentes (2026-12-08, D-19)
- [x] **Hechos que mezclan dos ataques** (2026-12-08, D-21): 7 cortes en `data/manual/hechos_partidos.csv` (Vipusa Ancón, Colonial/Línea 2, Vipusa SJM/El Triángulo, Santa Catalina/Sol de Oro VES, Mariscal Castilla/Av. Argentina, Callao/La Perla, Etmosa/Vipusa). El de Santa Anita/SMP del 22-ago-2025 ya no estaba mezclado.
- [x] El Agustino, 12-mar-2026 (2026-12-09): queda en **Los Chinos** (rutas 1185 y 1239), con la nueva columna `queda_empresa` de `hechos_unidos.csv`. La República y ATV dicen "Los Chinos" en su titular; "Simón Bolívar" sale solo en un resumen de Exitosa de tres buses quemados.
- [x] Callao, óvalo La Perla (11-ago-2026) (2026-12-09): "Sicario asesina a chofer de colectivo en el Callao" (América TV, 12-ago) se parte como hecho aparte con muerte (D-21). La combi del óvalo es otro vehículo y su chofer quedó herido. Es una sola nota: si otra fuente dice que fue la misma combi, se vuelve a unir.
- [x] Dudosos de transporte público (2026-12-08, D-21): Barrios Altos 7-nov (camioneta particular), SJL 25-abr y San Miguel 30-abr (sin indicio de transporte público) descartados.
- [x] Ataques contra locales, patios, paraderos o su vigilancia: marcados con la columna `blanco` y un filtro en el mapa (2026-12-08, D-22; 13 casos en `data/manual/hechos_blanco.csv`; 15 desde D-24). Los casos nuevos se marcan a mano.
- [ ] La fecha del hecho es la de la primera nota (publicación), no la del crimen. Se corrige a mano con `hechos_unidos.csv` (grupo de una fila).
- [x] `recolectar.py` usaba fechas UTC (2026-12-09): desde ahora guarda la fecha de Lima (UTC−5). Las 4 944 notas anteriores conservan la fecha UTC porque el RSS no se guardó con la hora; la tolerancia de ±1 día de `data/manual/` lo cubre.
- [x] Enlaces de Facebook sin el texto del post en la URL (2026-12-08): `mapa.py` deja solo el número del post, que abre igual.
- [x] Santa Anita y La Punta: centro fijo en `ubicar.py` (2026-12-08, P-11); los 14 ataques de Santa Anita ya salen en el mapa.
- [x] Mapa: el mes en curso se ve tenue y punteado en el histograma, con "va hasta el N" en el periodo (2026-12-08). La tabla por año y la tendencia ya usaban solo meses completos.
- [x] "Santo Cristo" (2026-12-09): ya estaba bien. Pachacamilla (Pachacámac, 7-oct) → 1097; Santo Cristo en Chorrillos (9-jun) → 1084, cuya ruta termina en Chorrillos.

## Tras ampliar el filtro (2026-12-09, D-23)
- [x] Lima Noroeste fiscal 4/18 → 8/18: faltaban colectiveros (el filtro no reconocía "colectivero") y el ataque a Vipusa en Puente Piedra (1-abr-2026), que un descarte borraba entero (P-16). Nuevas consultas `q1c_colectivero` y `q5c_noroeste` (Santa Rosa, Mi Perú, Ventanilla, Ancón).
- [x] Distritos fiscales (2026-12-09): la Resolución de la Fiscalía de la Nación N.° 462-2020-MP-FN (El Peruano) cambió el nombre de Ventanilla a **Lima Noroeste** y le dio competencia en **Ancón, Santa Rosa, Ventanilla, Mi Perú y Puente Piedra** (Puente Piedra salió de Lima Norte desde el 3-mar-2020). Es justo la lista de `validar.py`; Carabayllo sigue en Lima Norte. Noroeste queda en 8/18 y Norte en 46/70: la brecha de Noroeste es real, no de clasificación.
- [x] Carabayllo, 23-oct-2024 ("Pensé que ya estaba muerto"): el autor lo cuenta con víctimas (herido), con la nueva columna `queda_victimas` de `hechos_unidos.csv` (2026-12-09).
- [x] Rímac, 30-may / 1-jun-2026: el autor decidió separarlos (2026-12-09): el ataque al colectivo (30-may, sin muerte) y el asesinato del colectivero (1-jun) son dos hechos.
- [x] Callao, 7-jul-2025: "Sicarios asesinan a chofer, a niña de dos años…": el autor decidió dejarlo en la base (2026-12-09).
- [x] Callao, 12-ago-2026: "Sicario asesina a chofer de colectivo" (América TV) queda aparte con muerte, por decisión del autor (2026-12-09); el colectivo de la av. La Marina es la combi del óvalo La Perla.

## Tras la revisión con agentes Haiku (2026-12-18, D-24)
- [x] Los 365 hechos revisados por lotes y corregidos a mano (2026-12-18): quedan 356.
- [x] SMP, 14 y 15-feb-2026: el chofer de El Rápido y el de JC Bus quedan como dos hechos, por decisión del autor (2026-12-18). Podrían ser el mismo, pero ninguna nota lo confirma.
- [x] Callao, 19-jul-2025, "asesinan a joven conductor en la av. Canta": descartado por decisión del autor (2026-12-18); la nota no dice bus, combi, colectivo ni empresa (criterio de D-21).
- [x] SJM, 1 y 2-oct-2025, Vipusa: queda como un solo hecho, por decisión del autor (2026-12-18), aunque dos titulares del día 2 dicen "nueva balacera" y "por segunda vez".
- [ ] Siguen sin distrito 6 hechos: los titulares no lo dicen y no tienen texto archivado que lo aclare.
- [ ] Los lotes llevaban como máximo 5 titulares por hecho (los que guarda `ataques.csv`): un ataque mezclado en un hecho con más notas pudo pasar inadvertido.

## Tras `make diario` del 18-dic-2026
- [x] SJM, 16-dic-2026: la nota de Exitosa sobre un chofer de EMTRATASA (E.T. Tablada, "La 12") se une al asesinato del chofer de la 12 de Noviembre (15-dic), por decisión del autor (2026-12-18): a las dos empresas les dicen "La 12" y ningún otro medio informa de un segundo asesinato. Si aparece uno, se separan.

## Tras la auditoría del 22-dic-2026 (P-18, D-25)
- [ ] 5-feb-2025: "balean bus lleno de pasajeros en Lurín y dejan varios heridos" (Infobae) y "Balean bus en Chorrillos a un día del paro" (Exitosa) entran como hechos propios. Podrían ser el bus de Chama atacado ese día en Pachacámac; los titulares no lo aclaran y no hay textos archivados.
- [ ] 1-nov-2025, Chorrillos: "Chofer de la Línea T es baleado" (La República) se quita con el descarte de la suspensión de la Línea T. Parece el mismo ataque que el de la línea 52 de ese día; confirmar.
- [ ] "La Estrella" (Ancón, 18-feb-2026, y otro) cruza con rutas de tres empresas de nombre parecido; revisar el reparto.
- [ ] Interprovinciales: el filtro bota los titulares que dicen "interprovincial", así que `ataques.csv` no los tiene todos (D-14). No afecta al mapa.
- [ ] `.github/workflows/pages.yml`: GitHub avisa que las acciones usan Node.js 20, ya retirado. Hoy funcionan; subir sus versiones cuando salgan las nuevas.

## Tras la sesión 14 (2026-12-24, D-26, P-19)
- [ ] Fuentes nuevas (elige el autor): conseguir el mapa de Latina y compararlo caso por caso; solicitud de acceso a la información al Ministerio Público por la lista de los 214 casos (fecha, distrito, empresa, sin nombres).
- [ ] SJM, 14-dic-2026: ¿San Judas Tadeo (Exitosa) o Simón Bolívar (la policía, según dos notas)? Queda San Judas Tadeo.
- [ ] Callao, 17-jun-2026: cúster quemada "de la empresa HR", según una sola nota (Infobae). Queda sin empresa.
- [ ] Identificadores estables por hecho, para poder citarlo o corregirlo.
- [ ] Archivar primero una nota por cada hecho que aún no tiene enlace real (unos 240): daría textos para contrastar fecha y víctimas.
- [ ] Revisar a mano una muestra de 40 hechos con víctimas para medir cuántos están bien.
- [x] RSS directos de cinco medios en `make diario` (2026-12-24, D-27).
- [ ] ¿Cuentan los disparos a la **vivienda** de un transportista extorsionado (SMP, 24-dic-2026)? Hoy quedan fuera: D-22 solo incluye locales de la empresa.
- [x] `make directo` lo corre el autor a mano (2026-12-24); no se programa.
- [ ] Reintentar el texto de 33 notas de La República (8 ya lo tienen). Ya tienen enlace real, así que no necesitan a Google; pero `--reintentar` las mezcla con las que sí y se detiene con el primer 429: agregar antes una opción que tome solo las que ya tienen enlace.
