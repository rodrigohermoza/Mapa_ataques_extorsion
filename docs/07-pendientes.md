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
- [ ] Archivar el texto de todas las notas (`make archivar`, D-09): 44 de 1 902 hechas; la primera pasada se detuvo por el límite de Google (P-08). Volver a correr dejando pasar unas horas (~6 h con pausa de 8 s; se puede cortar y retomar).
- [ ] Copias en Internet Archive de todo el histórico (`make wayback`, ~20 h; correr por partes).
- [ ] Ver si se puede sacar el texto de La República (página armada con JavaScript); por ahora solo Wayback.
- [ ] Opcional: trazados de OSM para las ~53 rutas que existen.
- [x] Mapa: distritos coloreados, cambio entre años, tendencia de 3 meses y tabla por año (2026-12-05, D-15).
- [ ] Opcional: ataques por habitante (población por distrito del INEI; pedir aprobación para la descarga).

## Tras la auditoría de agentes (2026-12-08, D-19)
- [x] **Hechos que mezclan dos ataques** (2026-12-08, D-21): 7 cortes en `data/manual/hechos_partidos.csv` (Vipusa Ancón, Colonial/Línea 2, Vipusa SJM/El Triángulo, Santa Catalina/Sol de Oro VES, Mariscal Castilla/Av. Argentina, Callao/La Perla, Etmosa/Vipusa). El de Santa Anita/SMP del 22-ago-2025 ya no estaba mezclado.
- [ ] El Agustino, 12-mar-2026: las notas dicen "Simón Bolívar" y "Los Chinos" para el bus quemado; la empresa del hecho queda en Simón Bolívar por empate.
- [ ] Callao, óvalo La Perla (11-ago-2026): ¿"Sicario asesina a chofer de colectivo en el Callao" (12-ago) es el mismo ataque? Si lo es, hubo muerte; ahora cuenta sin muerte.
- [x] Dudosos de transporte público (2026-12-08, D-21): Barrios Altos 7-nov (camioneta particular), SJL 25-abr y San Miguel 30-abr (sin indicio de transporte público) descartados.
- [ ] **Decisión del autor:** ataques contra locales, terminales, paraderos o su vigilancia (Covida, La 57, granadas en un paradero, el policía que resguardaba el patio de El Rápido el 4-dic-2026): por ahora cuentan. ¿Separarlos de los ataques a unidades?
- [ ] La fecha del hecho es la de la primera nota (publicación), no la del crimen. Se corrige a mano con `hechos_unidos.csv` (grupo de una fila).
- [ ] `recolectar.py` usa fechas UTC: una nota de la noche de Lima puede caer al día siguiente.
- [x] Enlaces de Facebook sin el texto del post en la URL (2026-12-08): `mapa.py` deja solo el número del post, que abre igual.
- [x] Santa Anita y La Punta: centro fijo en `ubicar.py` (2026-12-08, P-11); los 14 ataques de Santa Anita ya salen en el mapa.
- [x] Mapa: el mes en curso se ve tenue y punteado en el histograma, con "va hasta el N" en el periodo (2026-12-08). La tabla por año y la tendencia ya usaban solo meses completos.
- [ ] "Santo Cristo" apunta a la 1084 en el índice; la nota de Pachacamilla podría ser la 1097.
