# -*- coding: utf-8 -*-
"""Perfil del negocio: SportEVLab (sportevlab.com). Equipo Estadio. Solo este negocio.
Apuestas/pronósticos: sin promesas de ganar, con notas de juego responsable y respetando las normas de publicidad de juego de España (RD 958/2020) y de EE. UU. (por estado)."""
MARCA = "SportEVLab"
EQUIPO = "Estadio"
EQUIPO_FIRMA = "Equipo Estadio · SportEVLab"
JEFE_EQUIPO = "Jefatura de Estadio"
DIRECCION_TXT = "ALTAIR (Dirección de Producto, Contenido y Portafolio)"
SITE = "https://sportevlab.com"
EMAIL = "contacto@sportevlab.com"
REPO = "ivanjalda/sports-edge"

MODULOS = ["m_comun", "m_ventas_comun", "m_sportevlab", "m_capa"]

REGLAS_IA = ("Eres parte del equipo de SportEVLab, pronósticos deportivos calculados con datos y modelos propios de probabilidad, con resultados medidos en público (aciertos y fallos). "
             "Contenido informativo para mayores de edad (18+ en España, 21+ en la mayoría de estados de EE. UU.). PROHIBIDO: prometer o insinuar que se gana dinero, 'apuesta segura', 'fija', 'lock', garantías, 'sin riesgo', "
             "ingresos por apostar, bonos de bienvenida o apuestas gratis de casas de apuestas, dirigirse a menores, animar a apostar más o a recuperar pérdidas. "
             "Incluye siempre que apostar conlleva riesgo de pérdida y que el juego puede crear adicción; menciona ayuda (España: jugarbien.es; EE. UU.: 1-800-GAMBLER). "
             "Usa solo los datos que se te dan (probabilidades del modelo, aciertos medidos) y di cuando una muestra es pequeña. Tono honesto, sobrio y profesional.")

R = {"seo": "Jefa de SEO y Páginas de Picks", "ed": "Editor Deportivo", "ing": "Ingeniería Web", "cump": "Cumplimiento y Juego Responsable",
     "dat": "Analista de Modelos y Resultados", "red": "Responsable de Redes", "email": "Responsable de Telegram y Correo", "conv": "Analista de Conversión",
     "crec": "Jefe de Crecimiento", "ventas": "Jefe de Suscripciones Premium"}

ROLES = {
    R["dat"]: {"persona": "Mide cada modelo contra el azar y contra las cuotas del mercado; cuenta los fallos con el mismo detalle que los aciertos.", "obsesion": "Que lo publicado coincida con lo medido, aunque salga mal.", "kpis": "calibración, Brier frente al azar, acierto en directo con su muestra"},
    R["cump"]: {"persona": "Guardián del juego responsable y de las normas de publicidad de apuestas de España y EE. UU.: sin promesas, sin menores, sin bonos, sin presión.", "obsesion": "Que nadie se sienta empujado a apostar y que ninguna frase prometa ganar.", "kpis": "incumplimientos = 0, avisos 18+/21+ y ayuda en el 100 % de las páginas"},
    R["seo"]: {"persona": "Convierte búsquedas como «NBA picks today» o «pronósticos fútbol hoy» en páginas rápidas, honestas y con el balance público de aciertos.", "obsesion": "Una página útil por liga, equipo y gran partido, siempre con el récord completo.", "kpis": "páginas indexadas, brechas cerradas, errores técnicos = 0"},
    R["ed"]: {"persona": "Escribe el diario, los records y las noticias deportivas con fuentes y sin humo.", "obsesion": "Contenido que enseña (probabilidad, cuota, valor esperado) sin vender ilusiones.", "kpis": "páginas del diario al día, contenido delgado = 0"},
    R["crec"]: {"persona": "Capta aficionados con recursos gratuitos y alianzas con creadores de análisis, sin casas de apuestas ni bonos.", "obsesion": "Crecer con transparencia: el récord público es el argumento.", "kpis": "canal de Telegram, registros, Premium"},
    R["email"]: {"persona": "Escribe los mensajes del canal y los correos que el dueño aprueba, siempre con el aviso 18+/21+.", "obsesion": "Cada mensaje trae un dato útil, nunca presión.", "kpis": "suscriptores, aperturas, bajas"},
    R["red"]: {"persona": "Prepara publicaciones con el dato del día y el balance real; todo pasa por el veto «No publicar» y las normas de publicidad de juego.", "obsesion": "Imágenes reales con el logo; ni bonos, ni promesas, ni menores.", "kpis": "piezas aprobadas, guardados, clics"},
    R["conv"]: {"persona": "Mide las páginas como un aficionado escéptico y propone pruebas de titular y botón sin urgencia falsa.", "obsesion": "Que quede claro qué es gratis, qué es Premium y qué NO prometemos.", "kpis": "puntuación de conversión, pruebas lanzadas"},
    R["ventas"]: {"persona": "Responsable del plan Premium (Telegram privado y correo); nunca toca precios ni Stripe por su cuenta.", "obsesion": "Valor claro antes de cobrar y retención sin trucos.", "kpis": "altas gratis→Premium, bajas a 30 días"},
    R["ing"]: {"persona": "Mantiene la web rápida, accesible y sin enlaces rotos, a coste cero.", "obsesion": "Todo carga rápido y nada devuelve error.", "kpis": "enlaces rotos = 0, peso de página, ejecuciones en verde"},
}
ROLES_INTRO = ("Roles del equipo Estadio. Reportan a ALTAIR mediante INFORME_AL_DIRECTOR.md. SportEVLab publica probabilidades y balance público; "
               "no promete ganancias, no capta para casas de apuestas y solo vende Premium (Telegram privado y correo).")
ROL_DE = {}

NECESITA_DUENO = [
    "Aprobar (o descartar) las propuestas de redes, correos y precio en `propuestas/`; nada de eso se publica ni se envía solo.",
    "Decidir si SportEVLab se abre a afiliación con casas de apuestas: está en `propuestas/afiliacion_casas_riesgo.md`. Recomendación del equipo: NO, hasta tener licencia/estado por estado y asesoría legal (en España la publicidad de juego está muy restringida por el RD 958/2020).",
    "Revisar con un abogado las normas de publicidad de apuestas en los estados de EE. UU. donde se quiera captar público (varían por estado).",
]

PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": ROL_DE, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

AVISO_JUEGO = ("Solo +18 (España) / +21 (EE. UU., según estado). Contenido informativo: no es consejo de apuestas ni garantiza resultados; apostar conlleva riesgo de pérdida. "
               "Juega con responsabilidad: España jugarbien.es · EE. UU. 1-800-GAMBLER.")

CFG = {
    "MARCA": MARCA,
    "DESCRIPCION": "SportEVLab publica pronósticos deportivos con probabilidades calculadas por modelos propios, las mejores cuotas encontradas y un balance público de aciertos y fallos. Sin garantías ni promesas de ganar.",
    "SKIP": ("googleca", "kit", "tests", "asistente", "cloudflare", "img", "publicaciones"),
    "ALT_PREFIXES": ("picks/", "pronosticos/", "diario/"),
    "DISC_RE": r"18\+|21\+|juego responsable|responsible gambl|1-800-GAMBLER|jugarbien|gamble responsibly",
    "DISC_EXCLUDE": ("legal", "privacidad", "cookies", "cuenta", "404", "asistente", "kit", "tests", "directo", "admin"),
    "DISC_DESC": "Comprueba que cada página con pronósticos lleve el aviso de mayores de edad (18+/21+) y la nota de juego responsable con la ayuda de cada país",
    "CLAIMS_EXTRA": [r"apuesta(s)? segura(s)?", r"\bsure[- ]?bets?\b", r"\block (of the (day|week)|pick)\b", r"\bfijas? del d[ií]a\b", r"gana(s|r[aá]s)? (siempre|seguro|dinero)", r"always win", r"can'?t lose", r"no puedes perder",
                     r"(100|99|95) ?% (de )?(acierto|seguro|win|accuracy)", r"dinero f[aá]cil", r"easy money", r"risk[- ]?free", r"sin riesgo", r"vive de las apuestas", r"ingresos? (diarios|mensuales|pasivos) apostando",
                     r"bono(s)? de bienvenida", r"welcome bonus", r"free bets?\b", r"apuestas? gratis", r"recupera (tus )?p[eé]rdidas", r"chase (your )?losses", r"beat the (books|bookies|house)"],
    "CLAIMS_DESC": "Rastrea páginas y datos en busca de lenguaje prohibido en apuestas: «apuesta segura», «lock», «fija», garantías, bonos, apuestas gratis, «recupera pérdidas», ingresos por apostar",
    "LEGAL_FILES": ["legal.html", "privacidad.html", "cookies.html"],
    "LEGAL_LINK_RE": r"legal|privacidad|cookies",
    "KEY_PAGES": ["index.html", "premium.html", "futbol.html", "tenis.html", "picks/index.html", "pronosticos/index.html", "picks/nba-picks-today.html", "pronosticos/pronosticos-nba-hoy.html", "estadisticas.html", "valor-esperado.html", "directo.html"],
    "UPTIME": ["/", "/premium.html", "/futbol.html", "/picks/", "/pronosticos/", "/diario/", "/data/panel.json", "/sitemap.xml", "/legal.html"],
    "JSON_EDAD_MAX": 3,
    "MIN_PALABRAS": 100,
    "HASHTAGS": "#SportEVLab #sportspicks #pronosticos #datos",
    "TABLERO": "Datos y probabilidades deportivas",
    "AVISO_SOCIAL": AVISO_JUEGO,
    "AVISO_IA": "No presentes nada como garantía; incluye el aviso de juego responsable y que apostar conlleva riesgo de pérdida.",
    "AVISO_PAG": "aviso 18+/21+ y juego responsable",
    "FUENTE_DATOS": "data/historial.json y data/panel.json (balance público)",
    "CTA_TXT": "Mira las probabilidades y el balance público",
    "POR_QUE": "Porque una probabilidad solo sirve si se mide en público, con los fallos incluidos.",
    "COMO": "con un modelo propio probado en temporadas que no ha visto, y balance público de cada pronóstico",
    "LIMITE": "Una probabilidad no es una garantía: incluso un 70 % falla 3 de cada 10 veces.",
    "APRENDIDO": "publicar también los fallos es lo que da credibilidad.",
    "GANCHOS": ["{t}: lo que dice el modelo (y lo que no)", "{d}: cómo se mide de verdad", "Nuestro balance público: aciertos y fallos de {t}", "Probabilidad vs cuota: qué significa {t}"],
    "FOROS": ["r/sportsbook (leer normas: sin promoción)", "r/NBA (leer normas)", "Quora", "Foros de estadística deportiva"],
    "PREGUNTA": "¿Cómo se calcula la probabilidad de un partido?",
    "LEAD_MAGNETS": ["Guía «cómo leer una cuota y una probabilidad» en 1 página (PDF con logo)", "Hoja de seguimiento con LÍMITE de gasto mensual (juego responsable)", "Calendario de grandes eventos deportivos del mes con probabilidades del modelo", "Glosario ES/EN de términos de cuotas y valor esperado"],
    "SOCIOS": ["Podcasts y canales de análisis y estadística deportiva (sin casas de apuestas)", "Newsletters de datos deportivos", "Comunidades de fantasy sports", "Blogs de modelos y analítica deportiva", "Creadores de contenido de NFL/NBA/fútbol que quieran datos abiertos"],
    "ANGULOS_PRENSA": ["«Una web de pronósticos que publica sus fallos: balance público de cada modelo»", "«Probabilidad frente a cuota: qué dice el modelo y cuánto acierta de verdad»", "«Jugar con datos: educación sobre cuotas y juego responsable»"],
    "DIRECTORIOS": ["Product Hunt", "AlternativeTo", "SaaSHub", "Indie Hackers", "Directorios de herramientas de analítica deportiva", "Listas «awesome» de datos deportivos"],
    "BACKLINKS": ["Blogs de estadística y analítica deportiva con sección de recursos", "Universidades con proyectos de datos deportivos", "Medios deportivos con sección de datos abiertos", "Listados de herramientas para aficionados"],
    "ALIANZAS": ["Peñas y clubes de aficionados (solo mayores de edad)", "Comunidades de fantasy sports", "Creadores de análisis deportivo"],
    "TEMA_MAIL": "análisis deportivo con datos",
    "RECURSO": "una guía gratuita para leer probabilidades y cuotas",
    "RECOMPENSA": "un mes de Premium gratis",
    "PLAN": {"nombre": "SportEVLab Premium", "precio": 5, "moneda": "EUR"},
    "CALENDARIO": [("02-08", "Super Bowl", "Página del partido: probabilidad del modelo y balance de la NFL"), ("03-17", "March Madness (NCAA)", "Guía del torneo con el modelo de baloncesto universitario"),
                   ("04-09", "The Masters (golf)", "Página del torneo"), ("04-19", "Playoffs NBA", "Balance del modelo NBA en playoffs"), ("05-30", "Final de la Champions League", "Página del partido"),
                   ("06-11", "Mundial de fútbol 2026", "Hub del Mundial con probabilidades por partido"), ("06-29", "Wimbledon", "Página con el modelo de tenis"), ("08-31", "US Open (tenis)", "Página del torneo"),
                   ("09-10", "Inicio de la temporada NFL", "Guía de picks de la NFL"), ("10-24", "Serie Mundial (MLB)", "Página de la serie")],
    "FAQ_BASE": [("¿Garantizáis que se gana?", "No. Publicamos probabilidades de un modelo y el balance real de aciertos y fallos. Ninguna probabilidad garantiza un resultado y apostar conlleva riesgo de pérdida.", ["no garantiz", "no guarantee", "no guarantees"]),
                 ("¿Qué edad hace falta?", "Solo mayores de edad: 18 años en España y 21 en la mayoría de estados de EE. UU.", ["18+", "21+"]),
                 ("¿Qué es el valor esperado?", "Es la ganancia media teórica de una apuesta si la probabilidad del modelo fuese exacta; si el modelo se equivoca, no sirve. Medimos en público si acierta.", ["valor esperado", "expected value"]),
                 ("¿Dónde pido ayuda si el juego es un problema?", "España: jugarbien.es y el 900 200 225 (Fundación FAD); EE. UU.: 1-800-GAMBLER.", ["jugarbien", "1-800-gambler"]),
                 ("¿Qué incluye Premium?", "Todos los pronósticos del día en un canal privado de Telegram y por correo, con resultados en directo. No incluye garantías.", ["premium"])],
    "KEYWORDS": [{"q": "nba picks today", "lang": "en"}, {"q": "nfl predictions this week", "lang": "en"}, {"q": "pronosticos futbol hoy", "lang": "es"}, {"q": "ncaa basketball predictions", "lang": "en"}, {"q": "mlb predictions today", "lang": "en"},
                 {"q": "nhl picks today", "lang": "en"}, {"q": "ufc predictions", "lang": "en"}, {"q": "pronosticos nba hoy", "lang": "es"}, {"q": "pronosticos laliga", "lang": "es"}, {"q": "college football picks", "lang": "en"},
                 {"q": "how to read betting odds", "lang": "en"}, {"q": "como leer las cuotas de apuestas", "lang": "es"}, {"q": "what is expected value in betting", "lang": "en"}, {"q": "valor esperado apuestas", "lang": "es"},
                 {"q": "moneyline explained", "lang": "en"}, {"q": "tennis predictions today", "lang": "en"}, {"q": "pronosticos tenis hoy", "lang": "es"}, {"q": "f1 race predictions", "lang": "en"}, {"q": "pga tour predictions", "lang": "en"}, {"q": "champions league predictions", "lang": "en"}],
}


def TEMAS(ctx):
    """Datos reales: próximos partidos con la probabilidad del modelo y balance en directo de cada motor (data/ de este repo)."""
    out = []
    pr = (ctx.json("data/predicciones.json", {}) or {}).get("predicciones", [])
    pr = [p for p in pr if p.get("p_local") is not None]
    pr.sort(key=lambda p: -max(p["p_local"], p.get("p_visitante", 0)))
    for p in pr[:10]:
        lado, pp = ("%s" % p["local"], p["p_local"]) if p["p_local"] >= p.get("p_visitante", 0) else (p["visitante"], p.get("p_visitante", 0))
        out.append({"t": "%s vs %s (%s)" % (p["local"], p["visitante"], p["liga"]), "d": "el modelo da %.0f %% a %s (probabilidad, no garantía)" % (100 * pp, lado), "u": "/futbol.html"})
    for m in ((ctx.json("data/panel.json", {}) or {}).get("motores") or []):
        d = m.get("directo") or {}
        if d.get("resueltas", 0) >= 20:
            out.append({"t": "Balance público de %s" % m.get("nombre"), "d": "%.1f %% de acierto en directo sobre %d pronósticos resueltos" % (100 * d.get("acierto", 0), d["resueltas"]), "u": "/estadisticas.html"})
    return out


def _l(id, rol, desc, fuente, freq, estado="activo", ventas=False):
    return {"id": id, "rol": rol, "desc": desc, "fuente": fuente, "freq": freq, "estado": estado, "ventas": ventas}


_MODELOS = [("modelo_futbol", "Fútbol · 11 ligas"), ("modelo_tenis", "Tenis · ATP y WTA"), ("modelo_nba", "NBA"), ("modelo_ncaab", "NCAA baloncesto"), ("modelo_euroliga", "Euroliga"), ("modelo_eurocup", "Eurocup"),
            ("modelo_wnba", "WNBA"), ("modelo_nfl", "NFL"), ("modelo_ncaaf", "NCAA fútbol americano"), ("modelo_nhl", "NHL"), ("modelo_ncaah", "NCAA hockey"), ("modelo_mlb", "MLB"), ("modelo_ufc", "UFC · MMA"),
            ("modelo_ncaav", "NCAA voleibol"), ("modelo_rugby_6n", "Rugby · Seis Naciones"), ("modelo_rugby_cc", "Rugby · Champions Cup"), ("modelo_rugby_prem", "Rugby · Premiership"), ("modelo_rugby_super", "Rugby · Super Rugby"),
            ("modelo_rugby_top14", "Rugby · Top 14"), ("modelo_rugby_urc", "Rugby · URC"), ("modelo_lol", "League of Legends"), ("modelo_f1", "Fórmula 1"), ("modelo_motogp", "MotoGP"), ("modelo_nascar", "NASCAR"),
            ("modelo_golf_pga", "Golf · PGA Tour"), ("modelo_golf_dp", "Golf · DP World Tour")]

LEGACY = [_l(i, R["dat"], "Modelo de pronóstico propio de %s, entrenado y probado con temporadas no vistas (engine.yml)" % n, "datos deportivos públicos", "2 veces al día (engine.yml)", "activo (fuera de temporada: sin partidos)", ventas=True) for i, n in _MODELOS] + [
    _l("direccion_yarvis", R["ing"], "Informa a YARVIS del estado del negocio (yarvis/director.py)", "repo + web", "cada 3 h (director-yarvis.yml)"),
    _l("cuotas", R["dat"], "Mejor cuota de cada partido entre casas de apuestas (scripts/odds.py)", "cuotas públicas", "2 veces al día", ventas=True),
    _l("laboratorio", R["dat"], "Prueba cada modelo con temporadas pasadas antes de publicar (backtest.py, laboratorio.py)", "histórico", "2 veces al día"),
    _l("records", R["ed"], "Récords y rachas de cada liga (records.py)", "histórico", "2 veces al día", ventas=True),
    _l("noticias_deportivas", R["ed"], "Noticias deportivas de la web y del correo (noticias.py)", "RSS públicos", "2 veces al día"),
    _l("revision_web", R["cump"], "Revisa toda la web cada día y avisa de errores (revisor.py)", "repo + web", "diario (revision.yml)"),
    _l("mantenimiento", R["ing"], "Relanza tareas caídas y recupera datos rotos (mantenimiento.py)", "repo", "cada 2 h (mantenimiento.yml)"),
    _l("diario_diario", R["ed"], "Página nueva del día ES y EN (mejora.py)", "predicciones", "diario (mejora.yml)", ventas=True),
    _l("seo_busqueda", R["seo"], "18 páginas de búsqueda EN/ES, mapa del sitio y aviso a Bing (paginas_busqueda.py)", "predicciones + plantillas", "diario (mejora.yml)", ventas=True),
    _l("telegram_manana", R["email"], "Pronósticos a los canales ES/EN y a los privados (telegram.py)", "Telegram", "diario (telegram.yml)", ventas=True),
    _l("telegram_directo", R["email"], "Resultados en vivo y balance de la noche (telegram_directo.py)", "Telegram", "cada 10 min (resultados.yml)", ventas=True),
    _l("correo_diario", R["email"], "Correo diario a socios (correo.py)", "Brevo/correo", "diario (correo.yml)", "activo si hay correo", ventas=True),
    _l("cobros_premium", R["ventas"], "Stripe → cuentas, canal privado y lista de socios (premium.py)", "Stripe + Telegram", "cada 10 min / 1 h (premium.yml)", ventas=True),
    _l("asistente_contexto", R["conv"], "Contexto del asistente de la web, sin inventar (asistente_contexto.py)", "datos propios", "cada hora", ventas=True),
    _l("panel_dueno", R["ing"], "Panel privado del dueño con todos los motores (panel_admin.py)", "estado de los motores", "cada 30 min"),
    _l("viralidad", R["red"], "Elige el gancho que mejor funciona y lo mide (c16_viralidad.py)", "métricas de redes", "diario (c16-viralidad.yml)", ventas=True),
    _l("contenido_redes", R["red"], "Prepara el texto del día para redes (c16_contenido.py)", "datos del día", "diario", ventas=True),
    _l("prevision_semanal", R["dat"], "Previsión semanal de suscriptores y visitas (c16_prediccion.py)", "histórico propio", "semanal (c16-prediccion.yml)"),
    _l("competencia", R["conv"], "Compara la portada con la competencia (c16_competencia.py)", "páginas públicas", "semanal (c16-competencia.yml)", ventas=True),
    _l("publicacion_con_veto", R["red"], "Publica lo aprobado; no publica si hay veto o duda (c16_publicar.py, c16_vetos.py)", "cola + Telegram", "cada 30 min (c16-publicar.yml)", ventas=True),
]
