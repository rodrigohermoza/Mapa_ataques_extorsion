# Rutas oficiales de la ATU: controles y cruce con ataques

Generado por `scripts/cruce_rutas.py` (`make procesar`). Fuente: respuesta SAIP de la ATU del 2026-11-24 (shapefile al 5-nov-2026, fichas técnicas y relación de rutas).

## Controles de calidad

| Control | Resultado |
|---|---|
| Rutas en el shapefile / fichas / Excel con RUC | 445 / 444 / 445 |
| Rutas sin ficha técnica válida | 1030 (el PDF «RUTA 1030» que envió la ATU es copia de la ficha 1130) |
| Rutas con ida y vuelta | 445 de 445 |
| Coordenadas dentro de Lima y Callao | sí (lat -12.494 a -11.726, lon -77.176 a -76.667) |
| Ataques con rutas candidatas acotadas al distrito del ataque (D-13) | 66 |
| Longitud del trazado vs. campo LONGITUD (±5 %) | 440 de 445 coinciden |
| Código antiguo distinto entre Plan 2024 y shapefile | 0  |
| Catálogo unificado | 494 rutas: 413 vigentes, 32 nuevas, 49 retiradas |

Rutas cuya longitud no cuadra (km): en todas, la ficha técnica coincide con el trazado, así que el desactualizado es el campo LONGITUD del shapefile.

| Ruta | LONGITUD shapefile | Ficha | Trazado |
|---|---|---|---|
| 1005 | 63.04 | 72.47 | 72.49 |
| 1057 | 83.36 | 78.58 | 78.62 |
| 1286 | 108.75 | 96.30 | 96.36 |
| 1338 | 81.02 | 91.98 | 92.00 |
| 1341 | 81.85 | 88.68 | 88.71 |

## Cruce con ataques

- Ataques: 341; con código de ruta: 172; con al menos una ruta con trazado: 172.
- Peso repartido entre rutas: 172.0 (debe ser igual a 172).
- Rutas retiradas que aparecen en ataques (sin trazado actual): 1335.
- Rutas con algún ataque: 117 de 494.

### 15 rutas con más ataques (ponderados)

| Ruta | Empresa | Estado | Ponderados | Posibles | Seguros |
|---|---|---|---|---|---|
| 1388 | EMPRESA DE TRANSPORTES Y SERVICIOS SAN PEDRO DE PAMPLONA S.A | vigente | 6.00 | 6 | 6 |
| 1180 | EMPRESA DE TRANSPORTES Y SERVICIOS NUEVA AMERICA S.A. | vigente | 5.00 | 5 | 5 |
| 1185 | EMPRESA DE TRANSPORTES URBANOS LOS CHINOS S.A. | vigente | 5.00 | 8 | 2 |
| 1092 | EMPRESA DE TRANSPORTES Y SERVICIOS MULTIPLES SAN GENARO S.A. | vigente | 4.00 | 4 | 4 |
| 1108 | EMP DE SERV DE TRANSP STA CATALINA S A | vigente | 4.00 | 4 | 4 |
| 1235 | EMPRESA TRANSP. SALAMANCA PARRAL S.A. | vigente | 4.00 | 4 | 4 |
| 1262 | EMPRESA DE TRANSPORTES 41 S.A. | vigente | 4.00 | 4 | 4 |
| 1240 | EMPRESA DE TRANSPORTES Y SERVICIOS VIRGEN DE LA PUERTA S.A. | vigente | 3.83 | 6 | 2 |
| 1258 | EMPRESA DE TRANSPORTES  LAS FLORES  S.A. | vigente | 3.50 | 4 | 3 |
| 1436 | EMPRESA DE TRANSPORTES Y SERVICIOS SAGRADO CORAZON DE COLLIQ | vigente | 3.25 | 4 | 3 |
| 1084 | EMPRESA CONSORCIO DE TRANSPORTES SANTO CRISTO S.A. - E.C.T.  | vigente | 3.00 | 4 | 2 |
| 1097 | EMPRESA DE TRANSPORTES SANTO CRISTO DE PACHACAMILLA SOCIEDAD | vigente | 3.00 | 3 | 3 |
| 1231 | EMPRESA DE TRANSPORTES,SERVICIOS,COMERCIALIZADORA,IMPORTADOR | vigente | 3.00 | 3 | 3 |
| 1239 | EMPRESA DE SERVICIOS MULTIPLES "EL CONDOR" SOCIEDAD ANONIMA  | vigente | 3.00 | 6 | 0 |
| 1471 | LINEA PERUANA DE TRANSPORTES SA | nueva | 3.00 | 3 | 3 |

### 15 empresas con más ataques (ponderados)

| Empresa | RUC | Rutas vigentes | Ponderados | Posibles |
|---|---|---|---|---|
| EMP DE SERV DE TRANSP STA CATALINA S A | 20100830362 | 3 | 9.00 | 9 |
| TRANSLIMA S.A. | 20136617746 | 6 | 8.00 | 8 |
| EMPRESA DE TRANSPORTES Y SERVICIOS VIRGEN DE LA PUERTA S.A. | 20156930963 | 3 | 6.00 | 6 |
| EMPRESA DE TRANSPORTES Y SERVICIOS SAN PEDRO DE PAMPLONA S.A | 20113339072 | 2 | 6.00 | 6 |
| EMPRESA DE TRANSPORTES URBANOS LOS CHINOS S.A. | 20194541008 | 1 | 5.00 | 8 |
| EMPRESA DE TRANSPORTES Y SERVICIOS NUEVA AMERICA S.A. | 20160058430 | 3 | 5.00 | 5 |
| EMPRESA DE TRANSPORTES UNIDOS DE PASAJEROS S.A 73 | 20134161176 | 3 | 5.00 | 5 |
| EMPRESA TRANSP. SALAMANCA PARRAL S.A. | 20109580083 | 1 | 4.00 | 4 |
| EMPRESA DE TRANSPORTES 41 S.A. | 20136831314 | 1 | 4.00 | 4 |
| EMPRESA DE TRANSPORTES Y SERVICIOS MULTIPLES SAN GENARO S.A. | 20160314452 | 3 | 4.00 | 4 |
| EMPRESA DE TRANSP Y SERVIC EL RAPIDO S.A | 20123356366 | 2 | 3.67 | 8 |
| EMPRESA DE TRANSPORTES  LAS FLORES  S.A. | 20172781005 | 1 | 3.50 | 4 |
| EMPRESA DE TRANSPORTES UNIDOS SOCIEDAD ANONIMA  - ETUSA | 20123526385 | 3 | 3.50 | 4 |
| EMPRESA DE TRANSPORTES Y SERVICIOS SAGRADO CORAZON DE COLLIQ | 20502751248 | 1 | 3.25 | 4 |
| EMPRESA DE SERVICIOS MULTIPLES "EL CONDOR" SOCIEDAD ANONIMA  | 20258494696 | 1 | 3.00 | 6 |
