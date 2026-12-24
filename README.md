# Ataques al transporte de Lima y Callao, línea por línea

Mapa de los ataques a choferes, cobradores, pasajeros y unidades del transporte urbano de Lima y Callao, agregados por
**línea, empresa y ruta** y por zona. Las cifras oficiales cuentan ataques por distrito, pero no dicen qué rutas sufren
más; este proyecto intenta responder eso con datos abiertos.

**Mapa:** https://rodrigohermoza.github.io/Mapa_ataques_extorsion/

## Cómo se arma
1. **Ataques:** titulares de Google Noticias desde agosto de 2024 y, desde diciembre de 2026, los canales de cinco medios. Las notas que cuentan el mismo hecho se agrupan y de
   ellas se extraen el distrito y la empresa con reglas, sin IA. Cada nota se archiva por si el medio la borra.
2. **Rutas:** la tabla oficial de rutas de la ATU (Plan Regulador 2024) y los trazados oficiales de las rutas
   autorizadas, obtenidos por la Ley de Transparencia (Ley 27806).
3. **Cruce:** cada ataque con empresa se une a su código de ruta y a su recorrido.
4. **Comparación:** se pone al lado de los totales del Ministerio Público. La base tiene 156 ataques con
   víctimas frente a los 164 oficiales comparables (agosto de 2024 a mayo de 2026, sin mototaxis ni taxis). Son
   cantidades parecidas; no se ha comparado caso por caso.

El análisis es **agregado** (por línea y zona): no identifica a víctimas ni a autores.

## Uso
Solo Python estándar, más `pypdf` para leer los PDF de la ATU.
```bash
make diario     # trae noticias nuevas y regenera todo
make procesar   # solo regenera tablas y mapa
make probar     # revisa reglas, correcciones y página
```
Resultados en `results/`. Documentación, decisiones y límites en [`docs/`](docs/README.md); estado actual en
[`docs/00-retomar.md`](docs/00-retomar.md).
