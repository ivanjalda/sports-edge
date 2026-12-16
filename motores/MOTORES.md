# MOTORES — SportEVLab

Equipo **Equipo de Motores · SportEVLab**. Total: **12 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | calibracion_motor | Analista de Datos | Métricas de calibración del motor presentes | semanal | ok · Calibración presente (acierto 0.4966, brier 0.6082) |
| 2 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | aviso · 2 archivos de datos llevan más de 10 días parados |
| 3 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 4 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | ok · Ningún enlace usa http:// inseguro |
| 5 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | aviso · 2 páginas sin favicon declarado |
| 6 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 7 | predicciones_frescas | Analista de Datos | El motor de predicción está activo y al día | diaria | ok · Motor de predicción activo (ajustado: 2026-12-11 11:43 UTC) |
| 8 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | ok · robots.txt presente y con el sitemap indicado |
| 9 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | ok · Todas las páginas públicas están en el sitemap |
| 10 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | aviso · 1 URLs del sitemap no tienen página |
| 11 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | ok · Cada página tiene un título único |
| 12 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | ok · Meta viewport presente en todas las páginas |
