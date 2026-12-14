# Evolución del equipo de motores · 2026-12-14

> PROPUESTA (no se aplica sola, no se borra ningún motor). — Equipo Estadio · SportEVLab

Basado en `estado/aprendizaje.json` (puntuación de utilidad en las últimas 30 ejecuciones).

## Sustituciones y reformas (10 % peor de cada grupo)
- **actions_salud** (motor, 71/100, área: Fiabilidad y coste). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
  - Sustituto posible `presupuesto_minutos`: Medir los minutos de Actions por workflow y proponer qué agrupar o espaciar
  - Sustituto posible `pruebas_de_humo`: Prueba de humo semanal de las páginas clave en móvil
- **contenido_mixto** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **duplicados_texto** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **noindex_accidental** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **publicidad_normas** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **revision_borradores** (motor, 71/100, área: Datos y producto). Aportar más: hoy repite casi lo mismo cada día. Pasarlo a semanal, o cambiar su salida para que genere acciones o piezas listas.
- **correo.yml** (workflow, 67/100, área: Captación por email). Arreglar primero la fiabilidad: revisar el último error, añadir reintentos y degradar con elegancia si falla la fuente.

## Motores nuevos propuestos hoy para los huecos
- Todas las áreas tienen al menos 3 motores.

## Propuestas anteriores que siguen pendientes de aprobar
- `fuente_alternativa` (2026-12-09): Añadir una segunda fuente de datos gratuita para contrastar la principal y avisar de discrepancias
- `cuadro_de_mando_datos` (2026-12-09): Panel único con frescura, cobertura y errores de cada conjunto de datos
- `secuencia_reenganche` (2026-12-11): Secuencia de 3 correos para suscriptores que llevan 30 días sin abrir
- `segmentos_intereses` (2026-12-11): Segmentar la lista por interés (según la página donde se apuntaron) y preparar un envío distinto por segmento
- `formulario_salida` (2026-12-12): Mensaje de salida con un recurso gratuito para quien se va sin apuntarse

— Equipo Estadio · SportEVLab
