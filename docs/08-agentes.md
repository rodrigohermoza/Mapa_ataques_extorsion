# Uso de agentes de IA

Registro por agente: función, qué hizo, tokens y tiempo.

| Fecha | Agente | Función | Qué hizo | Tokens | Tiempo |
|---|---|---|---|---|---|
| 2026-11-07 | web-fetch | Leer páginas web | Leyó el caso GTFS de Plaza Cívica (sin enlace de descarga) e intentó el artículo de LP Derecho (403) | 7 308 | 10 s |
| 2026-11-07 | web-fetch | Leer páginas web | Buscó las condiciones de uso de Moovit (solo halló un selector de país) y su programa de API comercial | 18 231 | 27 s |
| 2026-11-07 | web-fetch | Leer páginas web | Leyó la lista de rutas del blog infotransportenlima: campos, cantidad, primeras filas y fuentes | 25 556 | 31 s |
| 2026-11-20 | web-fetch | Leer páginas web | Intentó leer la guía de apelación al Tribunal de Transparencia (gob.pe/13540); la página respondió HTTP 418 | 7 106 | 9 s |
| 2026-12-07 | Sonnet (general) | Auditar hechos 2024-2025 | Buscó duplicados, notas que no son ataques y errores de empresa y distrito | 152 753 | 11 min 56 s |
| 2026-12-07 | Sonnet (general) | Auditar hechos 2026 | Ídem para 2026; halló unos 40 duplicados y seguimientos contados como ataques | 273 803 | 15 min 18 s |
| 2026-12-07 | Sonnet (general) | Auditar rutas y ubicaciones | Revisó códigos de ruta, cruces aproximados, lugares y fugas de datos personales en el mapa | 221 105 | 11 min 47 s |
| 2026-12-07 | Sonnet (general) | Revisar código de scripts | Revisó `extraer.py`, `lineas.py`, `ubicar.py` y `cruce_rutas.py`: regex, casos límite y privacidad | 240 589 | 13 min 11 s |
| 2026-12-08 | Sonnet (general) | Auditar hechos ago-2024 a jun-2025 | Tras el histórico nuevo: propuso 7 uniones, 10 descartes y correcciones de fecha y muerte (aplicadas las verificadas) | 73 809 | 57 s |
| 2026-12-08 | Sonnet (general) | Auditar hechos jul-2025 a mar-2026 | Propuso 16 uniones y 18 descartes, y señaló hechos que mezclan dos ataques | 122 046 | 6 min 6 s |
| 2026-12-08 | Sonnet (general) | Auditar hechos abr-2026 a dic-2026 | Propuso 21 uniones y 17 descartes, y correcciones de muerte y distrito | 97 490 | 4 min 57 s |
| 2026-12-18 | DeepSeek V4.1 Flash (gratis, OpenCode) | Revisar hechos por lotes | No llegó a trabajar: límite gratuito alcanzado (429) en el primer lote | 0 | 2 s |
| 2026-12-18 | Haiku (Explore) | Revisar hechos, lotes 1 a 3 | Leyó los titulares de 129 hechos (ago-2024 a oct-2025) y propuso 20 correcciones | 98 287 | 1 min 32 s |
| 2026-12-18 | Haiku (Explore) | Revisar hechos, lotes 4 a 6 | Ídem, 129 hechos (oct-2025 a jun-2026): 18 propuestas | 116 222 | 2 min |
| 2026-12-18 | Haiku (Explore) | Revisar hechos, lotes 7 a 9 | Ídem, 119 hechos (jun a dic-2026): 16 propuestas | 127 098 | 2 min 22 s |
| 2026-12-22 | Sonnet (general) | Auditar extracción, validación y correcciones a mano | Sobre una copia y sin red: 10 errores confirmados y 2 sospechas (asesinatos perdidos, víctimas mal contadas, filtro) | 252 236 | 5 min 17 s |
| 2026-12-22 | Sonnet (general) | Auditar recolección, archivo, ubicación y procesos | Ídem, con respuestas simuladas: 11 errores confirmados (copias de otra noticia, ventanas perdidas, corridas simultáneas) | 168 303 | 2 min 40 s |
| 2026-12-24 | Sonnet (general) | Buscar ejemplos de diseño | Leyó 12 páginas de referencia y dio 8 recomendaciones; 10 sitios no abrieron | 95 423 | 1 min 47 s |
| 2026-12-24 | Sonnet (general) | Buscar fuentes | Revisó observatorios, RSS, datos abiertos y prensa; sin base por hecho abierta | 143 603 | 2 min 32 s |
| 2026-12-24 | Sonnet (general) | Auditar código y proceso | Sobre una copia: 5 errores pequeños, lectura correcta del 95 % y 5 mejoras | 184 914 | 3 min 5 s |
| 2026-12-24 | Sonnet (general) | Contrastar casos con los textos | 99 hechos con texto: unas 45 correcciones propuestas; se aplicaron las comprobadas | 303 279 | 5 min 53 s |
