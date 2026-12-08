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
- [ ] **Callao/La Perla, ago-2026:** el hecho del 9-ago junta la combi de la ruta Lima–Callao (9-ago) con la combi del óvalo La Perla (11-12 ago). El hecho del 14-ago (cúster en La Perla) tomó la empresa Etmosa, que puede ser de otro ataque. Hace falta poder **partir** un hecho a mano, o leer los textos.
- [ ] **Hechos que mezclan dos ataques:**
  - Vipusa, Ancón, 10 y 12-sep-2024;
  - 22-ago-2025: Santa Anita y un explosivo en SMP;
  - 24-sep-2025: Huáscar/57 y Santa Catalina;
  - 1-oct-2025: Av. Colonial y obreros de la Línea 2;
  - 1-oct-2025: Vipusa y el chofer de SJM del 5-oct;
  - 12-mar-2026: El Agustino y buses quemados en VES;
  - 13-mar-2026: Callao, combi Mariscal Castilla y Av. Argentina del 17-mar, que no queda representado.
- [ ] Revisar si son transporte público (dudosos, se dejaron):
  - SJL, 25-abr-2026: "conductor tras balacera contra vehículo";
  - San Miguel, 30-abr-2026: falso delivery;
  - Barrios Altos, 7-nov-2026;
  - un policía que resguardaba a El Rápido (4-dic-2026).
- [ ] Ataques contra locales, terminales o paraderos (Covida, La 57, granadas en un paradero): por ahora cuentan. ¿Separarlos de los ataques a unidades?
- [ ] La fecha del hecho es la de la primera nota (publicación), no la del crimen. Se corrige a mano con `hechos_unidos.csv` (grupo de una fila).
- [ ] `recolectar.py` usa fechas UTC: una nota de la noche de Lima puede caer al día siguiente.
- [ ] Algunos enlaces de Facebook del mapa llevan el nombre de la víctima en la URL (D-08 permite los titulares; revisar si ocultarlos).
- [ ] Santa Anita no tiene polígono (P-11) ni centro de respaldo en `ubicar.py`.
- [ ] Mapa: la vista "por mes" trata los meses incompletos (el actual) como completos.
- [ ] "Santo Cristo" apunta a la 1084 en el índice; la nota de Pachacamilla podría ser la 1097.
