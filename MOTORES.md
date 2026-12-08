# Motores de SportEVLab

Inventario real a 08/12/2026: cada motor es una función que existe, funciona sola y se puede medir. No se cuenta dos veces la misma función.

**Total en marcha: 46** (26 de pronóstico + 20 del negocio) · **3 más hechos y esperando tu sí** (PR #3, #4, #9) · **objetivo: 70**.

## 1. Motores de pronóstico (26) — `engine.yml`, 2 veces al día
Cada liga tiene su propio modelo, entrenado y probado con temporadas que no ha visto. Se mide con el acierto en directo de lo publicado (`data/panel.json` → `directo`).

| # | Motor | Acierto en directo (resueltas) |
|---|---|---|
| 1 | Fútbol · 11 ligas | 50,8 % (366) |
| 2 | Tenis · ATP y WTA | 78,3 % (23) |
| 3 | NBA | 61,7 % (180) |
| 4 | NCAA baloncesto | 71,2 % (1.221) |
| 5 | Euroliga | 56,0 % (50) |
| 6 | Eurocup | 66,7 % (24) |
| 7 | WNBA | fuera de temporada |
| 8 | NFL | 66,1 % (56) |
| 9 | NCAA fútbol americano | 73,2 % (205) |
| 10 | NHL | 54,4 % (193) |
| 11 | NCAA hockey | 57,5 % (214) |
| 12 | MLB | fuera de temporada |
| 13 | UFC · MMA | 60,0 % (20) |
| 14 | NCAA voleibol | 78,7 % (595) |
| 15–20 | Rugby: Seis Naciones, Champions Cup, Premiership, Super Rugby, Top 14, URC | 60–71 % (27) / temporada |
| 21 | League of Legends | fuera de temporada |
| 22–25 | Fórmula 1, MotoGP, NASCAR, golf PGA Tour | temporada terminada |
| 26 | Golf DP World Tour | fuera de temporada |

## 2. Motores del negocio (20)
| # | Motor | Qué hace | Archivo | Cada cuánto | Cómo se mide |
|---|---|---|---|---|---|
| 27 | Dirección | informa a YARVIS del estado del negocio | yarvis/director.py | 3 h | estado.json al día |
| 28 | Cuotas | mejor cuota de cada partido entre casas de apuestas | scripts/odds.py | 2/día | partidos con cuota |
| 29 | Laboratorio | prueba cada modelo con temporadas pasadas antes de publicar | scripts/backtest.py, laboratorio.py | 2/día | acierto en prueba vs directo |
| 30 | Récords | récords y rachas de cada liga | scripts/records.py | 2/día | páginas de récords |
| 31 | Noticias | noticias deportivas de la web y del correo | scripts/noticias.py | 2/día | noticias nuevas |
| 32 | Revisión | revisa toda la web cada día y avisa de errores | scripts/revisor.py | diario | errores y avisos |
| 33 | Mantenimiento | relanza tareas caídas y recupera datos rotos | scripts/mantenimiento.py | 2 h | arreglos en 7 días |
| 34 | Diario | página nueva del día (ES y EN) | scripts/mejora.py | diario | páginas del Diario |
| 35 | SEO | 18 páginas de búsqueda EN/ES, mapa del sitio y aviso a Bing | scripts/paginas_busqueda.py, mejora.py | diario | páginas indexadas, respuesta de IndexNow |
| 36 | Telegram mañana | pronósticos a los canales ES/EN y a los privados | scripts/telegram.py | diario | mensajes enviados |
| 37 | Directo | resultados en vivo y balance de la noche | scripts/telegram_directo.py | cada 10 min | aciertos/fallos avisados |
| 38 | Correo | correo diario a socios | scripts/correo.py | diario | correos enviados |
| 39 | Cobros | Stripe → cuentas, canal privado y lista de socios | scripts/premium.py | 10 min / 1 h | socios activos |
| 40 | Asistente | contexto del asistente de la web (sin inventar) | scripts/asistente_contexto.py | 1 h | preguntas respondidas |
| 41 | Panel | panel privado del dueño con todos los motores | scripts/panel_admin.py | 30 min | panel al día |
| 42 | Viralidad | elige el gancho que mejor funciona y lo mide | scripts/c16_viralidad.py | diario | puntuación por gancho |
| 43 | Contenido | prepara el texto del día para redes | scripts/c16_contenido.py | diario | piezas preparadas |
| 44 | Previsión | previsión semanal de suscriptores y visitas | scripts/c16_prediccion.py | semanal | error de la previsión |
| 45 | Competencia | compara la portada con la competencia | scripts/c16_competencia.py | semanal (diario con PR #9) | temas detectados / mejora aplicada |
| 46 | Publicación con veto | publica lo aprobado; no publica si hay veto o duda | scripts/c16_publicar.py, c16_vetos.py | 30 min | publicadas / vetadas |

## 3. Hechos, esperando tu sí
- **Telegram personal y aviso de socios** (PR #3): cada usuario recibe sus pronósticos en privado; tú recibes cada alta y baja.
- **Redes con imagen y veto en el bot Premium** (PR #4): un solo publicador para Facebook e Instagram.
- **Competencia diaria con mejora aplicada** (PR #9) y **revisión sin falsos errores fuera de temporada** (PR #11).

## 4. Los siguientes hasta 70 (3 en PR + estos 20 = 69; el 70 sale de lo que mida mejor el embudo) (por orden de impacto en ventas)
Cada uno con función real y medida; ninguno repite otro.
1. **Embudo**: cuentas → verificadas → Telegram personal → Premium, cada día (mide la conversión).
2. **Recuperación de pagos fallidos**: aviso amable cuando Stripe marca un pago como fallido.
3. **Retención**: aviso a socios que no abren Telegram ni el correo en 14 días.
4. **Bienvenida**: 3 mensajes en 7 días para cada cuenta nueva (con tu veto).
5. **Prueba gratis**: control de los 7 días gratis (si apruebas el precio nuevo).
6. **Calibración**: comprueba que «70 %» acierta de verdad cerca del 70 % y avisa si se desvía.
7. **Alertas de valor**: cuando nuestra probabilidad supera la cuota en más de un 5 %.
8. **Cuotas americanas y zona horaria** en todos los avisos de EE. UU.
9. **Páginas por equipo** («Dallas Cowboys predictions»): una por equipo de NFL/NBA/NHL.
10. **Páginas por partido grande** (Super Bowl, March Madness, UFC numerados).
11. **Enlaces rotos**: revisa todos los enlaces internos cada día.
12. **Velocidad**: mide el peso de cada página y avisa si crece.
13. **Reseñas y testimonios reales** (solo de socios que lo autoricen).
14. **Boletín semanal** (Substack/Brevo) con el balance de la semana.
15. **Pinterest y X** con la imagen del día (cuando se abran).
16. **TikTok/YouTube Shorts**: vídeo corto del pronóstico del día (cuando se abran).
17. **Foros**: borradores semanales para Reddit/Quora con datos (con tu veto).
18. **Precios de la competencia**: vigila sus precios cada semana.
19. **Fraude**: detecta cuentas que comparten el enlace privado.
20. **Informe mensual al dueño**: ingresos, socios, acierto y lo que más vende.
