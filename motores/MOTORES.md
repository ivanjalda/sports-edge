# MOTORES — SportEVLab

Equipo **Equipo de Motores · SportEVLab**. Total: **106 motores reales** de la fábrica (tope 200). Corren juntos cada noche (`motores/ejecutar.py`, workflow `fabrica-motores.yml`). Trabajan solo dentro de este negocio; no tocan precios ni pagos y no publican nada solos.

| # | Motor | Rol | Qué vigila | Frecuencia | Último estado |
|---|---|---|---|---|---|
| 1 | ancho_completo_diario | Ingeniería Web | Ancho completo (regla del dueno) en la seccion diario | semanal | pendiente ·  |
| 2 | ancho_completo_picks | Ingeniería Web | Ancho completo (regla del dueno) en la seccion picks | semanal | pendiente ·  |
| 3 | ancho_completo_pronosticos | Ingeniería Web | Ancho completo (regla del dueno) en la seccion pronosticos | semanal | pendiente ·  |
| 4 | ancho_completo_raiz | Ingeniería Web | Ancho completo (regla del dueno) en la seccion (raíz) | semanal | pendiente ·  |
| 5 | calibracion_motor | Analista de Datos | Métricas de calibración del motor presentes | semanal | ok · Calibración presente (acierto 0.4966, brier 0.6082) |
| 6 | canonical_absoluto_diario | Jefa de SEO | Canonical absoluto (https) en la seccion diario | semanal | pendiente ·  |
| 7 | canonical_absoluto_picks | Jefa de SEO | Canonical absoluto (https) en la seccion picks | semanal | pendiente ·  |
| 8 | canonical_absoluto_pronosticos | Jefa de SEO | Canonical absoluto (https) en la seccion pronosticos | semanal | ok · Canonical absoluto en pronosticos |
| 9 | canonical_absoluto_raiz | Jefa de SEO | Canonical absoluto (https) en la seccion (raíz) | semanal | pendiente ·  |
| 10 | canonical_diario | Jefa de SEO | Enlace canónico en la sección diario | semanal | pendiente ·  |
| 11 | canonical_picks | Jefa de SEO | Enlace canónico en la sección picks | semanal | pendiente ·  |
| 12 | canonical_pronosticos | Jefa de SEO | Enlace canónico en la sección pronosticos | semanal | ok · Canónico presente en pronosticos |
| 13 | canonical_raiz | Jefa de SEO | Enlace canónico en la sección (raíz) | semanal | pendiente ·  |
| 14 | datos_frescos | Analista de Datos | Datos que llevan demasiado tiempo sin actualizarse | diaria | aviso · 2 archivos de datos llevan más de 10 días parados |
| 15 | datos_validos | Analista de Datos | Archivos de datos con JSON válido | diaria | ok · Todos los data/*.json son JSON válido |
| 16 | enlace_externo_seguro_diario | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion diario | semanal | pendiente ·  |
| 17 | enlace_externo_seguro_picks | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion picks | semanal | pendiente ·  |
| 18 | enlace_externo_seguro_pronosticos | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion pronosticos | semanal | pendiente ·  |
| 19 | enlace_externo_seguro_raiz | Ingeniería Web | Enlaces externos en nueva pestana seguros en la seccion (raíz) | semanal | ok · Enlaces externos seguros en (raíz) |
| 20 | enlaces_externos_https | Ingeniería Web | Enlaces que usan http:// en vez de https:// | semanal | pendiente ·  |
| 21 | enlaces_rotos_diario | Ingeniería Web | Enlaces internos rotos en la sección diario | diaria | aviso · 305 enlaces internos rotos en diario |
| 22 | enlaces_rotos_picks | Ingeniería Web | Enlaces internos rotos en la sección picks | diaria | aviso · 116 enlaces internos rotos en picks |
| 23 | enlaces_rotos_pronosticos | Ingeniería Web | Enlaces internos rotos en la sección pronosticos | diaria | aviso · 116 enlaces internos rotos en pronosticos |
| 24 | enlaces_rotos_raiz | Ingeniería Web | Enlaces internos rotos en la sección (raíz) | diaria | aviso · 15 enlaces internos rotos en (raíz) |
| 25 | favicon | Ingeniería Web | Favicon declarado en todas las páginas | mensual | pendiente ·  |
| 26 | feed_valido | Analista de Datos | Feeds RSS/Atom con XML válido | semanal | pendiente ·  |
| 27 | h1_unico_diario | Jefa de SEO | Un H1 único por página en la sección diario | semanal | pendiente ·  |
| 28 | h1_unico_picks | Jefa de SEO | Un H1 único por página en la sección picks | semanal | pendiente ·  |
| 29 | h1_unico_pronosticos | Jefa de SEO | Un H1 único por página en la sección pronosticos | semanal | pendiente ·  |
| 30 | h1_unico_raiz | Jefa de SEO | Un H1 único por página en la sección (raíz) | semanal | pendiente ·  |
| 31 | h2_presente_diario | Jefa de SEO | Subtitulos H2 presentes en la seccion diario | semanal | pendiente ·  |
| 32 | h2_presente_picks | Jefa de SEO | Subtitulos H2 presentes en la seccion picks | semanal | pendiente ·  |
| 33 | h2_presente_pronosticos | Jefa de SEO | Subtitulos H2 presentes en la seccion pronosticos | semanal | pendiente ·  |
| 34 | h2_presente_raiz | Jefa de SEO | Subtitulos H2 presentes en la seccion (raíz) | semanal | aviso · 1 paginas sin ningun <h2> en (raíz) |
| 35 | heading_orden_diario | Jefa de SEO | Orden de encabezados sin saltos en la seccion diario | semanal | pendiente ·  |
| 36 | heading_orden_picks | Jefa de SEO | Orden de encabezados sin saltos en la seccion picks | semanal | pendiente ·  |
| 37 | heading_orden_pronosticos | Jefa de SEO | Orden de encabezados sin saltos en la seccion pronosticos | semanal | pendiente ·  |
| 38 | heading_orden_raiz | Jefa de SEO | Orden de encabezados sin saltos en la seccion (raíz) | semanal | pendiente ·  |
| 39 | html_lang_diario | Ingeniería Web | Atributo lang en <html> en la seccion diario | mensual | pendiente ·  |
| 40 | html_lang_picks | Ingeniería Web | Atributo lang en <html> en la seccion picks | mensual | pendiente ·  |
| 41 | html_lang_pronosticos | Ingeniería Web | Atributo lang en <html> en la seccion pronosticos | mensual | pendiente ·  |
| 42 | html_lang_raiz | Ingeniería Web | Atributo lang en <html> en la seccion (raíz) | mensual | pendiente ·  |
| 43 | img_alt_diario | Ingeniería Web | Imágenes con texto alternativo en la sección diario | semanal | pendiente ·  |
| 44 | img_alt_picks | Ingeniería Web | Imágenes con texto alternativo en la sección picks | semanal | pendiente ·  |
| 45 | img_alt_pronosticos | Ingeniería Web | Imágenes con texto alternativo en la sección pronosticos | semanal | pendiente ·  |
| 46 | img_alt_raiz | Ingeniería Web | Imágenes con texto alternativo en la sección (raíz) | semanal | pendiente ·  |
| 47 | img_src_existe_diario | Ingeniería Web | Imagenes internas que existen en la seccion diario | diaria | ok · Todas las imagenes internas existen en diario |
| 48 | img_src_existe_picks | Ingeniería Web | Imagenes internas que existen en la seccion picks | diaria | ok · Todas las imagenes internas existen en picks |
| 49 | img_src_existe_pronosticos | Ingeniería Web | Imagenes internas que existen en la seccion pronosticos | diaria | ok · Todas las imagenes internas existen en pronosticos |
| 50 | img_src_existe_raiz | Ingeniería Web | Imagenes internas que existen en la seccion (raíz) | diaria | aviso · 1 imagenes internas que no existen en (raíz) |
| 51 | jsonld_diario | Jefa de SEO | Datos estructurados (schema.org) en la sección diario | semanal | pendiente ·  |
| 52 | jsonld_picks | Jefa de SEO | Datos estructurados (schema.org) en la sección picks | semanal | pendiente ·  |
| 53 | jsonld_pronosticos | Jefa de SEO | Datos estructurados (schema.org) en la sección pronosticos | semanal | pendiente ·  |
| 54 | jsonld_raiz | Jefa de SEO | Datos estructurados (schema.org) en la sección (raíz) | semanal | pendiente ·  |
| 55 | lang_html | Cumplimiento y Transparencia | Atributo lang en <html> de todas las páginas | mensual | pendiente ·  |
| 56 | logo_marca_diario | Ingeniería Web | Logo o nombre de marca visible en la seccion diario | semanal | pendiente ·  |
| 57 | logo_marca_picks | Ingeniería Web | Logo o nombre de marca visible en la seccion picks | semanal | pendiente ·  |
| 58 | logo_marca_pronosticos | Ingeniería Web | Logo o nombre de marca visible en la seccion pronosticos | semanal | pendiente ·  |
| 59 | logo_marca_raiz | Ingeniería Web | Logo o nombre de marca visible en la seccion (raíz) | semanal | pendiente ·  |
| 60 | meta_charset_diario | Ingeniería Web | Codificacion <meta charset> en la seccion diario | mensual | ok · charset declarado en diario |
| 61 | meta_charset_picks | Ingeniería Web | Codificacion <meta charset> en la seccion picks | mensual | pendiente ·  |
| 62 | meta_charset_pronosticos | Ingeniería Web | Codificacion <meta charset> en la seccion pronosticos | mensual | pendiente ·  |
| 63 | meta_charset_raiz | Ingeniería Web | Codificacion <meta charset> en la seccion (raíz) | mensual | pendiente ·  |
| 64 | metas_duplicadas | Jefa de SEO | Meta descripciones repetidas en varias páginas | semanal | pendiente ·  |
| 65 | metas_unicas_diario | Jefa de SEO | Meta descripciones unicas dentro de la seccion diario | semanal | pendiente ·  |
| 66 | metas_unicas_picks | Jefa de SEO | Meta descripciones unicas dentro de la seccion picks | semanal | pendiente ·  |
| 67 | metas_unicas_pronosticos | Jefa de SEO | Meta descripciones unicas dentro de la seccion pronosticos | semanal | ok · Meta descripciones unicas en pronosticos |
| 68 | metas_unicas_raiz | Jefa de SEO | Meta descripciones unicas dentro de la seccion (raíz) | semanal | ok · Meta descripciones unicas en (raíz) |
| 69 | og_imagen_diario | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion diario | semanal | pendiente ·  |
| 70 | og_imagen_picks | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion picks | semanal | ok · og:image correcto en picks |
| 71 | og_imagen_pronosticos | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion pronosticos | semanal | ok · og:image correcto en pronosticos |
| 72 | og_imagen_raiz | Jefa de SEO | Imagen social (og:image) declarada y real en la seccion (raíz) | semanal | pendiente ·  |
| 73 | open_graph_diario | Jefa de SEO | Open Graph para compartir en redes en la sección diario | semanal | pendiente ·  |
| 74 | open_graph_picks | Jefa de SEO | Open Graph para compartir en redes en la sección picks | semanal | ok · Open Graph completo en picks |
| 75 | open_graph_pronosticos | Jefa de SEO | Open Graph para compartir en redes en la sección pronosticos | semanal | pendiente ·  |
| 76 | open_graph_raiz | Jefa de SEO | Open Graph para compartir en redes en la sección (raíz) | semanal | pendiente ·  |
| 77 | predicciones_frescas | Analista de Datos | El motor de predicción está activo y al día | diaria | ok · Motor de predicción activo (ajustado: 2026-12-11 11:43 UTC) |
| 78 | robots_sitemap | Cumplimiento y Transparencia | robots.txt presente y con el sitemap indicado | semanal | ok · robots.txt presente y con el sitemap indicado |
| 79 | seo_meta_diario | Jefa de SEO | Meta descripción en la sección diario | semanal | ok · Meta descripción presente en 27 páginas de diario |
| 80 | seo_meta_picks | Jefa de SEO | Meta descripción en la sección picks | semanal | pendiente ·  |
| 81 | seo_meta_pronosticos | Jefa de SEO | Meta descripción en la sección pronosticos | semanal | pendiente ·  |
| 82 | seo_meta_raiz | Jefa de SEO | Meta descripción en la sección (raíz) | semanal | pendiente ·  |
| 83 | seo_titulos_diario | Jefa de SEO | Títulos <title> mejorables en la sección diario | semanal | ok · Títulos correctos en 27 páginas de diario |
| 84 | seo_titulos_picks | Jefa de SEO | Títulos <title> mejorables en la sección picks | semanal | aviso · 9 páginas con el título mejorable en picks |
| 85 | seo_titulos_pronosticos | Jefa de SEO | Títulos <title> mejorables en la sección pronosticos | semanal | pendiente ·  |
| 86 | seo_titulos_raiz | Jefa de SEO | Títulos <title> mejorables en la sección (raíz) | semanal | aviso · 2 páginas con el título mejorable en (raíz) |
| 87 | sin_placeholder_diario | Jefa de SEO | Sin texto de relleno en la seccion diario | semanal | pendiente ·  |
| 88 | sin_placeholder_picks | Jefa de SEO | Sin texto de relleno en la seccion picks | semanal | ok · Sin texto de relleno en picks |
| 89 | sin_placeholder_pronosticos | Jefa de SEO | Sin texto de relleno en la seccion pronosticos | semanal | pendiente ·  |
| 90 | sin_placeholder_raiz | Jefa de SEO | Sin texto de relleno en la seccion (raíz) | semanal | pendiente ·  |
| 91 | sitemap_cobertura | Jefa de SEO | Páginas públicas que faltan en el sitemap | semanal | ok · Todas las páginas públicas están en el sitemap |
| 92 | sitemap_huerfanos | Jefa de SEO | URLs del sitemap que ya no tienen página | semanal | pendiente ·  |
| 93 | texto_pobre_diario | Analista de Conversión | Páginas con poco contenido en la sección diario | semanal | pendiente ·  |
| 94 | texto_pobre_picks | Analista de Conversión | Páginas con poco contenido en la sección picks | semanal | pendiente ·  |
| 95 | texto_pobre_pronosticos | Analista de Conversión | Páginas con poco contenido en la sección pronosticos | semanal | pendiente ·  |
| 96 | texto_pobre_raiz | Analista de Conversión | Páginas con poco contenido en la sección (raíz) | semanal | pendiente ·  |
| 97 | titulos_duplicados | Jefa de SEO | Títulos repetidos en varias páginas | semanal | pendiente ·  |
| 98 | titulos_unicos_diario | Jefa de SEO | Titulos unicos dentro de la seccion diario | semanal | pendiente ·  |
| 99 | titulos_unicos_picks | Jefa de SEO | Titulos unicos dentro de la seccion picks | semanal | pendiente ·  |
| 100 | titulos_unicos_pronosticos | Jefa de SEO | Titulos unicos dentro de la seccion pronosticos | semanal | pendiente ·  |
| 101 | titulos_unicos_raiz | Jefa de SEO | Titulos unicos dentro de la seccion (raíz) | semanal | ok · Titulos unicos en (raíz) |
| 102 | twitter_card_diario | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion diario | semanal | pendiente ·  |
| 103 | twitter_card_picks | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion picks | semanal | ok · twitter:card en todas las paginas de picks |
| 104 | twitter_card_pronosticos | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion pronosticos | semanal | pendiente ·  |
| 105 | twitter_card_raiz | Jefa de SEO | Tarjeta de Twitter/X declarada en la seccion (raíz) | semanal | pendiente ·  |
| 106 | viewport | Ingeniería Web | Meta viewport para móvil en todas las páginas | mensual | pendiente ·  |
