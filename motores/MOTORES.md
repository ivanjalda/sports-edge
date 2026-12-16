# MOTORES — SportEVLab

Equipo **Equipo de Motores · SportEVLab**. Total: **24 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | calibracion_motor | Analista de Datos | Métricas de calibración del motor presentes | semanal | pendiente ·  |
| 2 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | aviso · 2 archivos de datos llevan más de 10 días parados |
| 3 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 4 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | pendiente ·  |
| 5 | enlaces_rotos_diario | Ingeniería Web | Enlaces internos rotos en la sección diario | diaria | aviso · 305 enlaces internos rotos en diario |
| 6 | enlaces_rotos_picks | Ingeniería Web | Enlaces internos rotos en la sección picks | diaria | aviso · 116 enlaces internos rotos en picks |
| 7 | enlaces_rotos_pronosticos | Ingeniería Web | Enlaces internos rotos en la sección pronosticos | diaria | aviso · 116 enlaces internos rotos en pronosticos |
| 8 | enlaces_rotos_raiz | Ingeniería Web | Enlaces internos rotos en la sección (raíz) | diaria | aviso · 15 enlaces internos rotos en (raíz) |
| 9 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | pendiente ·  |
| 10 | feed_valido | Analista de Datos | Feeds RSS/Atom con XML válido | semanal | ok · Este sitio no publica feed RSS |
| 11 | img_alt_diario | Ingeniería Web | Imágenes con texto alternativo en la sección diario | semanal | ok · Todas las imágenes con alt en diario |
| 12 | img_alt_picks | Ingeniería Web | Imágenes con texto alternativo en la sección picks | semanal | ok · Todas las imágenes con alt en picks |
| 13 | img_alt_pronosticos | Ingeniería Web | Imágenes con texto alternativo en la sección pronosticos | semanal | ok · Todas las imágenes con alt en pronosticos |
| 14 | img_alt_raiz | Ingeniería Web | Imágenes con texto alternativo en la sección (raíz) | semanal | aviso · 1 páginas con imágenes sin alt en (raíz) |
| 15 | lang_html | Cumplimiento y Transparencia | Atributo lang en <html> de todas las páginas | mensual | ok · Atributo lang presente en todas las páginas |
| 16 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | ok · Cada página tiene su meta descripción |
| 17 | predicciones_frescas | Analista de Datos | El motor de predicción está activo y al día | diaria | ok · Motor de predicción activo (ajustado: 2026-12-11 11:43 UTC) |
| 18 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | pendiente ·  |
| 19 | seo_titulos_diario | Jefa de SEO | Títulos <title> mejorables en la sección diario | semanal | ok · Títulos correctos en 27 páginas de diario |
| 20 | seo_titulos_raiz | Jefa de SEO | Títulos <title> mejorables en la sección (raíz) | semanal | aviso · 2 páginas con el título mejorable en (raíz) |
| 21 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | pendiente ·  |
| 22 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | aviso · 1 URLs del sitemap no tienen página |
| 23 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | pendiente ·  |
| 24 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | ok · Meta viewport presente en todas las páginas |
