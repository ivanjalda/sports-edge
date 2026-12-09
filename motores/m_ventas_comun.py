# -*- coding: utf-8 -*-
"""Motores de ventas y captación comunes (borradores listos para usar, siempre dentro de este negocio y con su marca).
Todo sale como PROPUESTA en propuestas/: nada se publica, se envía ni se cobra solo (precios, pagos, Stripe, descuentos, correos a clientes
y redes públicas pasan por aprobación o por el aviso de Telegram «🚫 No publicar»)."""
import json
import re
from datetime import datetime, timedelta, timezone

from base import HOY, MOTORES, claims_ok, esc, motor, rotar, texto_plano, titulo_de
from perfil import CFG, EMAIL, R, SITE, TEMAS

M = CFG["MARCA"]
LOGO = CFG.get("LOGO_NOTA", "logo de %s visible" % M)
AVISO = CFG.get("AVISO_SOCIAL", "")
FOTO = ("Imagen: foto o captura REAL de la web con el logo de %s; sin renders planos ni recortes con borde feo (filtro redes_calidad)." % M)


def _temas(ctx, n=6, salto=0):
    t = TEMAS(ctx) or CFG.get("TEMAS_BASE", [])
    return rotar(t, n, salto) if t else []


def _limpio(txt):
    ok, malos = claims_ok(txt)
    for rx in CFG.get("CLAIMS_EXTRA", []):
        for m in re.finditer(rx, txt, re.I):
            antes = txt[max(0, m.start() - 60):m.start()]
            if not re.search(r"(?i)\b(no|not|never|nunca|ni|sin|without|n't|cannot)\b", antes):
                ok = False
                malos = list(malos) + [m.group(0)]
    return ok, malos


def _pieza(ctx, id, titulo, plantilla, prompt=None, tokens=1400):
    """Escribe la propuesta (IA gratuita si hay clave y pasa el filtro de promesas; si no, la plantilla)."""
    texto, origen = plantilla, "plantilla"
    if prompt:
        t = ctx.ia(prompt, "Escribe en el idioma pedido, con datos solo del contexto, sin promesas de resultados.", tokens)
        if t and _limpio(t)[0]:
            texto, origen = t, "ia"
    ok, malos = _limpio(texto)
    if not ok:
        texto, origen = plantilla, "plantilla"
    ctx.propuesta(id, titulo, "%s\n\n_Origen del texto: %s. Marca: %s. Contacto: %s._" % (texto, origen, M, EMAIL), tipo="borrador de ventas")
    return origen


def _resumen_temas(ts):
    return "; ".join("%s (%s)" % (t["t"], t.get("d", "")) for t in ts[:3]) or "sin datos hoy"


def _lista(ts, f):
    return "\n".join(f(i + 1, t) for i, t in enumerate(ts)) or "- (sin datos hoy: se rellenará con la próxima actualización)"


@motor("pinterest_pines", R["red"], "Calendario de 7 pines (título, descripción con palabras clave, tablero) con foto real y logo; formato 2:3", "datos propios del negocio", "semanal", ventas=True)
def pinterest_pines(ctx):
    ts = _temas(ctx, 7)
    cuerpo = ("## Pines de la semana (cada uno con enlace a %s y %s)\n\n%s\n\n%s\n%s" % (SITE, FOTO, _lista(ts, lambda i, t: "%d. **%s** — descripción: %s %s Entra en %s%s. Tablero sugerido: %s." % (
        i, t["t"][:95], t["t"], t.get("d", ""), SITE, t.get("u", ""), CFG.get("TABLERO", M))), "Hashtags: " + CFG.get("HASHTAGS", ""), AVISO))
    o = _pieza(ctx, "pinterest_pines", "Pinterest: 7 pines de la semana", cuerpo)
    return {"resumen": "7 pines preparados (%s) con temas: %s" % (o, _resumen_temas(ts)), "acciones": ["Aprobar los 7 pines de la semana (propuestas/pinterest_pines.md)"]}


@motor("tiktok_ganchos", R["red"], "Guiones de 20-30 s para TikTok/Reels/Shorts con gancho, 3 puntos y cierre; rotan sin repetirse", "datos propios + banco de ganchos", "semanal", ventas=True, ia=True)
def tiktok_ganchos(ctx):
    ts = _temas(ctx, 5, 3)
    ganchos = CFG.get("GANCHOS", ["{t}: lo que casi nadie mira", "3 cosas sobre {t}"])
    bloques = []
    for i, t in enumerate(ts):
        g = ganchos[(i + datetime.now(timezone.utc).toordinal()) % len(ganchos)].format(t=t["t"], d=t.get("d", ""))
        bloques.append("### Guion %d\n- Gancho (0-2 s, texto en pantalla): %s\n- Punto 1: %s\n- Punto 2: %s\n- Punto 3: qué mirar o dónde comprobarlo en %s\n- Cierre: %s\n- Pie de vídeo: %s %s" % (
            i + 1, g, t.get("d", t["t"]), CFG.get("PUNTO2", "El dato viene de una fuente comprobable y se actualiza cada día."), SITE, CFG.get("CTA_TXT", "Míralo gratis en la web"), CFG.get("HASHTAGS", ""), AVISO))
    cuerpo = "## 5 guiones (vídeo vertical con logo de %s; imágenes reales, nada de renders)\n\n%s" % (M, "\n\n".join(bloques))
    prompt = "Escribe 5 guiones de TikTok de 25 segundos para %s (%s). Temas: %s. %s Español sencillo y una versión corta en inglés de cada gancho. Sin promesas." % (M, CFG["DESCRIPCION"], _resumen_temas(ts), AVISO)
    o = _pieza(ctx, "tiktok_ganchos", "TikTok/Reels/Shorts: 5 guiones", cuerpo, prompt)
    return {"resumen": "5 guiones (%s) sobre %s" % (o, _resumen_temas(ts)), "acciones": ["Aprobar guiones de TikTok/Reels"]}


@motor("instagram_carruseles", R["red"], "Carruseles de 6 diapositivas (texto por diapositiva + pie con aviso) con capturas reales y logo", "datos propios del negocio", "semanal", ventas=True)
def instagram_carruseles(ctx):
    ts = _temas(ctx, 3, 1)
    bl = []
    for i, t in enumerate(ts):
        bl.append("### Carrusel %d: %s\n1. Portada: %s (logo de %s arriba)\n2. Por qué importa: %s\n3. El dato: %s\n4. Cómo se mide o se comprueba en %s\n5. Lo que NO podemos asegurar: %s\n6. Cierre: guarda este carrusel y %s (%s)\n_Pie: %s_" % (
            i + 1, t["t"], t["t"], M, CFG.get("POR_QUE", "Ayuda a decidir con datos reales y no con impulsos."), t.get("d", ""), SITE, CFG.get("LIMITE", "Los datos pasados no aseguran resultados futuros."), CFG.get("CTA_TXT", "entra en la web"), SITE + t.get("u", ""), AVISO or "Información con fines informativos."))
    o = _pieza(ctx, "instagram_carruseles", "Instagram: 3 carruseles", "## Carruseles de la semana (%s)\n\n%s" % (FOTO, "\n\n".join(bl)))
    return {"resumen": "3 carruseles preparados sobre %s" % _resumen_temas(ts), "acciones": ["Aprobar carruseles de Instagram"]}


@motor("youtube_guiones", R["red"], "Guion de vídeo largo (5-7 min) y 3 Shorts con capítulos y descripción optimizada", "datos propios + brechas SEO", "semanal", ventas=True)
def youtube_guiones(ctx):
    ts = _temas(ctx, 4, 2)
    t0 = ts[0] if ts else {"t": M, "d": "", "u": ""}
    cuerpo = ("## Vídeo largo: «%s» (5-7 min)\n- 0:00 Gancho: %s\n- 0:30 Qué vamos a ver y de dónde salen los datos (%s)\n- 1:30 Paso a paso con la web abierta\n- 4:30 Límites: %s\n- 5:30 Resumen y enlace: %s%s\n\n"
              "Descripción (primeras 2 líneas con palabras clave): %s — %s\nCapítulos y enlace a %s en la 1.ª línea.\n\n## 3 Shorts\n%s\n\n%s") % (
        t0["t"], t0.get("d", t0["t"]), SITE, CFG.get("LIMITE", "los datos pasados no aseguran nada futuro"), SITE, t0.get("u", ""), M, CFG["DESCRIPCION"], SITE,
        _lista(ts[1:] or ts, lambda i, t: "- Short %d: %s — %s" % (i, t["t"], t.get("d", ""))), AVISO)
    _pieza(ctx, "youtube_guiones", "YouTube: 1 vídeo largo + 3 Shorts", cuerpo)
    return {"resumen": "Guion largo sobre «%s» + 3 Shorts" % t0["t"], "acciones": ["Aprobar guion de YouTube"]}


@motor("x_hilos", R["red"], "Hilos de 5 publicaciones para X con el dato del día y enlace a la página que lo explica", "datos propios del negocio", "semanal", ventas=True)
def x_hilos(ctx):
    ts = _temas(ctx, 2, 4)
    bl = []
    for i, t in enumerate(ts):
        bl.append("### Hilo %d\n1/ %s: %s\n2/ Por qué: %s\n3/ Cómo lo medimos: %s\n4/ Lo que no sabemos: %s\n5/ Todo en %s%s %s" % (
            i + 1, t["t"], t.get("d", ""), CFG.get("POR_QUE", "Para decidir con datos."), CFG.get("COMO", "con datos públicos y reglas fijas"), CFG.get("LIMITE", "no es una garantía"), SITE, t.get("u", ""), AVISO))
    _pieza(ctx, "x_hilos", "X: 2 hilos de la semana", "\n\n".join(bl))
    return {"resumen": "2 hilos preparados: %s" % _resumen_temas(ts), "acciones": ["Aprobar hilos de X"]}


@motor("linkedin_post", R["red"], "Dos publicaciones semanales para LinkedIn con tono profesional, datos propios y enlace", "datos propios del negocio", "semanal", ventas=True, ia=True)
def linkedin_post(ctx):
    ts = _temas(ctx, 2, 5)
    cuerpo = "\n\n".join("### Post %d\n%s\n\n%s\n\nLo que hemos aprendido: %s\nMás en %s%s\n%s" % (i + 1, t["t"], t.get("d", ""), CFG.get("APRENDIDO", "medir en público obliga a ser honestos."), SITE, t.get("u", ""), AVISO) for i, t in enumerate(ts))
    o = _pieza(ctx, "linkedin_post", "LinkedIn: 2 publicaciones", cuerpo, "Escribe 2 publicaciones de LinkedIn de 120 palabras para %s (%s) sobre: %s. %s Tono profesional, sin promesas." % (M, CFG["DESCRIPCION"], _resumen_temas(ts), AVISO))
    return {"resumen": "2 publicaciones (%s)" % o, "acciones": ["Aprobar publicaciones de LinkedIn"]}


@motor("reddit_quora", R["red"], "Borradores de respuestas útiles y transparentes para Reddit/Quora/foros (declara que somos la marca, aporta valor antes de enlazar, cero spam)", "datos propios + preguntas típicas", "semanal", ventas=True, ia=True)
def reddit_quora(ctx):
    ts = _temas(ctx, 4, 2)
    foros = CFG.get("FOROS", ["r/personalfinance", "Quora"])
    bl = []
    for i, t in enumerate(ts):
        bl.append("### Respuesta %d · foro sugerido: %s\nPregunta típica: «%s»\nRespuesta: %s. Explica el porqué en 3 frases útiles, sin enlace en la primera mitad. %s\nDivulgación obligatoria: «Soy parte del equipo de %s; el dato viene de %s, no es una recomendación personal.»\nEnlace SOLO si aporta y la norma del foro lo permite: %s%s" % (
            i + 1, foros[i % len(foros)], CFG.get("PREGUNTA", "¿Cómo puedo comprobar esto por mi cuenta?") + " (" + t["t"] + ")", t.get("d", t["t"]), CFG.get("LIMITE", ""), M, SITE, SITE, t.get("u", "")))
    cuerpo = "## Reglas: leer las normas de cada comunidad, no repetir enlaces, responder preguntas reales, esperar 24 h entre respuestas.\n\n" + "\n\n".join(bl) + "\n\n" + AVISO
    o = _pieza(ctx, "reddit_quora", "Foros: 4 borradores de respuesta (divulgados, sin spam)", cuerpo,
               "Escribe 4 respuestas útiles para foros sobre: %s. Cada una: valor primero, divulgación de que eres del equipo de %s, enlace opcional al final. %s" % (_resumen_temas(ts), M, AVISO))
    return {"resumen": "4 borradores de foro (%s)" % o, "acciones": ["Revisar y publicar a mano 1-2 respuestas útiles esta semana"]}


@motor("email_bienvenida", R["email"], "Secuencia de bienvenida de 5 correos (ES y EN) para Brevo: valor primero, venta suave al final", "datos propios + guías", "mensual", ventas=True, ia=True)
def email_bienvenida(ctx):
    ts = _temas(ctx, 3)
    mk = CFG.get("MAIL_ES", ["Bienvenida: qué vas a recibir", "Cómo sacarle partido el primer día", "Un dato que te sorprenderá", "Preguntas que nos hacen más", "Si te sirve, esto es lo siguiente"])
    cuerpo = "## Secuencia de 5 correos (día 0, 1, 3, 5, 8). Remitente: %s <%s>. Pie: baja con un clic, dirección postal de la empresa.\n\n" % (M, EMAIL)
    for i, asunto in enumerate(mk):
        t = ts[i % len(ts)] if ts else {"t": M, "d": ""}
        cuerpo += "### Correo %d — %s\nPreheader: %s\nCuerpo: Gracias por unirte a %s. %s. %s\nBotón: %s → %s\n\n" % (i + 1, asunto, t["t"], M, t.get("d", ""), CFG.get("LIMITE", ""), CFG.get("CTA_TXT", "Abrir la web"), SITE + t.get("u", ""))
    cuerpo += AVISO
    o = _pieza(ctx, "email_bienvenida", "Brevo: secuencia de bienvenida (5 correos)", cuerpo, "Redacta una secuencia de bienvenida de 5 correos (ES y EN) para %s (%s), valor primero. Sin promesas. %s" % (M, CFG["DESCRIPCION"], AVISO), 1800)
    return {"resumen": "Secuencia de 5 correos (%s). No se envía: Brevo la carga el dueño." % o, "dueno": ["Aprobar la secuencia de bienvenida (propuestas/email_bienvenida.md) para cargarla en Brevo"]}


@motor("email_reactivacion", R["email"], "Correos para suscriptores dormidos (30/60/90 días sin abrir): recordatorio útil, encuesta de una pregunta y despedida amable", "datos propios del negocio", "mensual", ventas=True)
def email_reactivacion(ctx):
    cuerpo = ("## 3 correos de reactivación (se envían solo a quien aprobó recibirlos)\n"
              "1. Día 30 sin abrir — Asunto: «Esto es lo nuevo en %s». Una sola novedad útil + botón a %s.\n"
              "2. Día 60 — Asunto: «¿Sigue siendo útil para ti?». Una pregunta con 3 botones (sí / menos correos / no).\n"
              "3. Día 90 — Asunto: «Te dejamos tranquilo». Se da de baja solo si no responde; enlace para volver cuando quiera.\n"
              "Reglas: baja con un clic, sin urgencia falsa, sin culpar. %s") % (M, SITE, AVISO)
    _pieza(ctx, "email_reactivacion", "Brevo: reactivación de suscriptores dormidos", cuerpo)
    return {"resumen": "3 correos de reactivación 30/60/90 días preparados", "acciones": []}


@motor("newsletter_semanal", R["email"], "Boletín semanal con los 3 datos de la semana y un solo botón, listo para pegar en Brevo", "datos propios del negocio", "semanal", ventas=True, ia=True)
def newsletter_semanal(ctx):
    ts = _temas(ctx, 3)
    cuerpo = "## Asunto: %s · lo más útil de la semana\n\n%s\n\nBotón único: %s → %s\n%s" % (M, _lista(ts, lambda i, t: "%d. **%s** — %s (más en %s%s)" % (i, t["t"], t.get("d", ""), SITE, t.get("u", ""))), CFG.get("CTA_TXT", "Abrir la web"), SITE, AVISO)
    o = _pieza(ctx, "newsletter_semanal", "Brevo: boletín semanal", cuerpo, "Redacta un boletín semanal breve para %s con estos 3 datos: %s. %s" % (M, _resumen_temas(ts), AVISO))
    return {"resumen": "Boletín semanal (%s) con %s" % (o, _resumen_temas(ts)), "acciones": ["Aprobar y programar el boletín en Brevo"]}


@motor("lead_magnets", R["email"], "Imanes de suscriptores (plantillas, listas, calendarios) sacados del contenido real para captar el email a cambio de valor", "datos propios del negocio", "mensual", ventas=True)
def lead_magnets(ctx):
    ideas = CFG.get("LEAD_MAGNETS", ["Lista de comprobación descargable", "Calendario del mes", "Plantilla de seguimiento"])
    cuerpo = "## Ideas de imán (PDF/hoja gratis con el logo de %s, sin promesas)\n\n%s\n\nFormulario: nombre + email + casilla de consentimiento; correo de entrega con enlace seguro; entra en la secuencia de bienvenida." % (M, "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(ideas)))
    _pieza(ctx, "lead_magnets", "Lead magnets propuestos", cuerpo)
    return {"resumen": "%d imanes propuestos" % len(ideas), "acciones": ["Elegir 1 imán y encargar su PDF"]}


@motor("afiliados_socios", R["crec"], "Lista de socios y afiliados objetivo con plantilla de contacto honesta y condiciones transparentes", "datos propios + tipos de socio", "mensual", ventas=True)
def afiliados_socios(ctx):
    socios = CFG.get("SOCIOS", ["blogs del sector", "newsletters del sector"])
    cuerpo = ("## Tipos de socio objetivo\n%s\n\n## Plantilla de primer contacto\nAsunto: Colaboración con %s\nHola, soy parte del equipo de %s (%s). Creo que a tu audiencia le puede servir %s. "
              "Propuesta: acceso gratuito para que lo pruebes y, si te encaja, un enlace con comisión declarada abiertamente como enlace de afiliación. Sin presión. Responde a %s.\n") % (
        "\n".join("- " + s for s in socios), M, M, SITE, CFG["DESCRIPCION"], EMAIL)
    _pieza(ctx, "afiliados_socios", "Socios y afiliados objetivo", cuerpo)
    return {"resumen": "%d tipos de socio con plantilla" % len(socios), "acciones": ["Contactar 3 socios del primer tipo de la lista"]}


@motor("prensa_pitches", R["crec"], "Ángulos de prensa y respuestas a periodistas con datos verificables propios", "datos propios del negocio", "mensual", ventas=True, ia=True)
def prensa_pitches(ctx):
    ts = _temas(ctx, 3, 2)
    ang = CFG.get("ANGULOS_PRENSA", ["Datos abiertos del sector"])
    cuerpo = "## Ángulos\n%s\n\n## Datos verificables esta semana\n%s\n\nContacto de prensa: %s. Fuente de cada dato: %s." % ("\n".join("- " + a for a in ang), _lista(ts, lambda i, t: "- %s: %s" % (t["t"], t.get("d", ""))), EMAIL, SITE)
    o = _pieza(ctx, "prensa_pitches", "Prensa: ángulos y respuestas", cuerpo, "Escribe 3 ángulos de prensa de 3 líneas para %s con estos datos: %s. Sin exageraciones." % (M, _resumen_temas(ts)))
    return {"resumen": "%d ángulos de prensa (%s)" % (len(ang), o), "acciones": []}


@motor("directorios_gratis", R["crec"], "Fichas listas para directorios gratuitos y comparadores (descripción de 60/160/500 caracteres con la marca)", "datos propios + lista de directorios", "mensual", ventas=True)
def directorios_gratis(ctx):
    d = CFG["DESCRIPCION"]
    cuerpo = "## Descripciones\n- 60: %s\n- 160: %s\n- 500: %s %s\n\n## Directorios gratuitos\n%s\n\nUsar siempre el correo %s y el logo oficial." % (
        d[:60], d[:160], d[:300], CFG.get("EXTRA_500", ""), "\n".join("- " + x for x in CFG.get("DIRECTORIOS", ["Product Hunt", "AlternativeTo"])), EMAIL)
    _pieza(ctx, "directorios_gratis", "Directorios gratuitos: fichas", cuerpo)
    return {"resumen": "%d directorios con fichas" % len(CFG.get("DIRECTORIOS", [])), "acciones": ["Dar de alta 2 directorios esta semana"]}


@motor("calendario_estacional", R["crec"], "Calendario de campañas por fechas reales del sector, con la fecha de preparación de cada contenido", "calendario del sector", "semanal", ventas=True)
def calendario_estacional(ctx):
    hoy = datetime.now(timezone.utc).date()
    prox = []
    for mmdd, nombre, idea in CFG.get("CALENDARIO", []):
        m, d = [int(x) for x in mmdd.split("-")]
        f = datetime(hoy.year, m, d).date()
        if f < hoy:
            f = datetime(hoy.year + 1, m, d).date()
        prox.append(((f - hoy).days, f.isoformat(), nombre, idea))
    prox.sort()
    cuerpo = "## Próximas fechas (preparar el contenido 10 días antes)\n\n" + "\n".join("- %s (en %d días): %s → %s" % (f, dd, n, i) for dd, f, n, i in prox[:8])
    _pieza(ctx, "calendario_estacional", "Calendario estacional de campañas", cuerpo)
    return {"resumen": "Próxima fecha: %s (en %s días)" % (prox[0][2], prox[0][0]) if prox else "Sin fechas definidas", "acciones": ["Preparar contenido para " + prox[0][2]] if prox and prox[0][0] <= 21 else []}


@motor("backlinks_prospectos", R["crec"], "Lista de páginas objetivo para conseguir enlaces (recursos, listados, universidades, medios del sector) y plantilla de contacto", "tipos de sitio + datos propios", "mensual", ventas=True)
def backlinks_prospectos(ctx):
    tipos = CFG.get("BACKLINKS", ["listados de recursos del sector"])
    cuerpo = "## Dónde pedir un enlace\n%s\n\n## Plantilla\nHola, vi vuestra página de recursos sobre %s. En %s (%s) tenemos %s, que puede completar vuestro listado. Si os encaja, ¿lo añadís? Gracias — %s" % (
        "\n".join("- " + t for t in tipos), CFG.get("TEMA_MAIL", "este tema"), M, SITE, CFG.get("RECURSO", "una guía gratuita con datos propios"), M)
    _pieza(ctx, "backlinks_prospectos", "Backlinks: dónde y cómo pedirlos", cuerpo)
    return {"resumen": "%d tipos de sitio para enlaces" % len(tipos), "acciones": []}


@motor("alianzas_comunidades", R["crec"], "Alianzas con clubes, comunidades y creadores pequeños del sector (sesión o recurso gratuito a cambio de difusión)", "datos propios + tipos de comunidad", "mensual", ventas=True)
def alianzas_comunidades(ctx):
    cs = CFG.get("ALIANZAS", ["comunidades de Discord y Telegram del sector"])
    cuerpo = "## Con quién\n%s\n\n## Oferta\nSesión o recurso gratuito de %s para su comunidad, con crédito visible. Nada de comisiones ocultas. %s" % ("\n".join("- " + c for c in cs), M, AVISO)
    _pieza(ctx, "alianzas_comunidades", "Alianzas con comunidades", cuerpo)
    return {"resumen": "%d tipos de comunidad" % len(cs), "acciones": []}


@motor("referidos_propuesta", R["crec"], "Programa de referidos sin dinero en efectivo (recompensa en acceso o contenido) con reglas anti-abuso; SOLO propuesta", "datos propios del negocio", "mensual", ventas=True)
def referidos_propuesta(ctx):
    cuerpo = ("## Propuesta (no se activa sola)\n- Quien invita a 3 personas que se registran gratis recibe %s.\n- Anti-abuso: una recompensa por correo verificado, límite de 5 al mes, sin recompensas por cuentas del mismo dominio.\n"
              "- Comunicación: «Invita a quien le pueda servir %s». Sin presión ni promesas.\n- Medición: registros por invitación, abandono, coste cero.") % (CFG.get("RECOMPENSA", "un mes de acceso ampliado"), M)
    _pieza(ctx, "referidos_propuesta", "Referidos: propuesta", cuerpo)
    return {"resumen": "Propuesta de referidos sin dinero", "dueno": ["Decidir si se activa el programa de referidos (propuestas/referidos_propuesta.md)"]}


@motor("pricing_propuesta", R["ventas"], "Analiza el precio del plan de pago y propone pruebas (precio, plan anual, prueba gratis) con cálculo de ingresos; SOLO propuesta, nunca toca precios ni Stripe", "plan actual + hipótesis", "mensual", ventas=True)
def pricing_propuesta(ctx):
    plan = CFG.get("PLAN")
    if not plan:
        return {"resumen": "Este negocio no vende plan propio (ingresa por afiliación): sin propuesta de precio", "estado": "ok"}
    p = plan["precio"]
    filas = []
    for nuevo in (p, round(p * 1.4, 2), round(p * 1.8, 2)):
        for conv in (0.01, 0.02):
            filas.append("| %.2f %s | %.0f%% | %d | %.0f |" % (nuevo, plan["moneda"], conv * 100, 100, 100 * conv * nuevo))
    cuerpo = ("## Plan actual: %s a %s %s/mes\nHipótesis del dueño: un precio demasiado bajo puede transmitir desesperación. Se propone PROBAR, no cambiar:\n"
              "- Prueba A: mantener el precio. Prueba B: subir un 40 %%. Prueba C: plan anual con 2 meses gratis.\n- Medir: conversión gratis→pago, bajas a 30 días, ingresos por 100 visitas.\n\n"
              "| Precio | Conversión supuesta | Visitas | Ingresos por 100 visitas |\n|---|---|---|---|\n%s\n\nNada se aplica sin aprobación del dueño; Stripe no se toca desde aquí.") % (plan["nombre"], p, plan["moneda"], "\n".join(filas))
    _pieza(ctx, "pricing_propuesta", "Precio del plan: propuesta de pruebas", cuerpo)
    return {"resumen": "Propuesta de 3 pruebas de precio para %s (sin tocar Stripe)" % plan["nombre"], "dueno": ["Decidir qué prueba de precio se hace (propuestas/pricing_propuesta.md)"]}


@motor("resenas_reales", R["crec"], "Gestiona solo opiniones REALES (con permiso, origen y fecha); descarta cualquier otra y prepara la petición honesta", "data/opiniones.json", "semanal", ventas=True)
def resenas_reales(ctx):
    d = ctx.json("data/opiniones.json", {}) or {}
    ops = d.get("opiniones", d if isinstance(d, list) else [])
    buenas = [o for o in ops if isinstance(o, dict) and o.get("permiso") and o.get("fecha") and o.get("origen")]
    cuerpo = ("## Petición honesta de opinión\nAsunto: ¿Nos cuentas cómo te ha ido con %s?\nTexto: Si te ha servido, ¿nos dejas una opinión sincera (buena o mala)? Solo la publicaremos con tu permiso y con la fecha. Gracias.\n\n"
              "Válidas hoy: %d de %d. Reglas: nada inventado, nada comprado, nada con cifras de dinero.") % (M, len(buenas), len(ops))
    _pieza(ctx, "resenas_reales", "Opiniones reales: petición y control", cuerpo)
    return {"resumen": "%d opiniones válidas de %d en data/opiniones.json" % (len(buenas), len(ops)), "metricas": {"validas": len(buenas), "total": len(ops)}}


@motor("faq_pendientes", R["conv"], "Detecta las preguntas frecuentes del negocio que aún no están contestadas en la web y las redacta", "FAQ base + texto del sitio", "semanal", ventas=True)
def faq_pendientes(ctx):
    todo = " ".join(texto_plano(h).lower() for h in ctx.paginas().values())
    faltan = []
    for q, a, claves in CFG.get("FAQ_BASE", []):
        if not any(k in todo for k in claves):
            faltan.append((q, a))
    cuerpo = "## Preguntas sin respuesta visible en la web\n\n" + ("\n\n".join("**%s**\n%s" % (q, a) for q, a in faltan) or "Todas las preguntas base ya están contestadas.")
    _pieza(ctx, "faq_pendientes", "FAQ pendientes de publicar", cuerpo)
    return {"estado": "ok" if not faltan else "aviso", "resumen": "%d preguntas frecuentes sin respuesta en la web" % len(faltan), "acciones": ["Publicar la FAQ «%s»" % faltan[0][0]] if faltan else []}


@motor("seo_brechas", R["seo"], "Compara las búsquedas objetivo del negocio con las páginas que ya tenemos y propone las páginas nuevas que faltan (con esquema y preguntas)", "lista de búsquedas + páginas del repo", "semanal", ventas=True)
def seo_brechas(ctx):
    pags = {r: (titulo_de(h) + " " + " ".join(re.findall(r"(?is)<h[12][^>]*>(.*?)</h[12]>", h))).lower() for r, h in ctx.paginas().items()}
    cubiertas, huecos = [], []
    for k in CFG.get("KEYWORDS", []):
        toks = [t for t in re.findall(r"[a-záéíóúñü0-9$]+", k["q"].lower()) if len(t) > 2]
        mejor = max(((sum(1 for t in toks if t in txt), r) for r, txt in pags.items()), default=(0, ""))
        (cubiertas if toks and mejor[0] >= max(2, len(toks) - 1) else huecos).append((k, mejor[1]))
    cuerpo = "## Búsquedas sin página propia (%d)\n\n" % len(huecos)
    for k, _ in huecos[:10]:
        cuerpo += "### «%s» (%s)\n- H1: %s\n- Secciones: qué es, cómo funciona, cómo comprobarlo, límites y preguntas frecuentes\n- Datos: %s\n- Aviso legal: %s\n- Ruta: /%s/\n\n" % (
            k["q"], k.get("lang", "es"), k["q"].capitalize(), CFG.get("FUENTE_DATOS", "datos propios del negocio"), CFG.get("AVISO_PAG", "el que corresponda"), re.sub(r"[^a-z0-9]+", "-", k["q"].lower()).strip("-"))
    _pieza(ctx, "seo_brechas", "SEO: páginas nuevas que faltan", cuerpo)
    return {"estado": "ok", "resumen": "%d búsquedas objetivo: %d cubiertas · %d sin página" % (len(cubiertas) + len(huecos), len(cubiertas), len(huecos)),
            "acciones": ["Crear página para «%s»" % huecos[0][0]["q"]] if huecos else [], "metricas": {"cubiertas": len(cubiertas), "huecos": len(huecos)}}


@motor("cro_paginas", R["conv"], "Puntúa las páginas clave como un visitante impaciente (titular, botón, prueba, preguntas, contacto, aviso) y ordena las que más conversión pierden", "páginas clave del repo", ventas=True)
def cro_paginas(ctx):
    res = []
    for rel in CFG.get("KEY_PAGES", ["index.html"]):
        h = ctx.leer(rel)
        if not h:
            continue
        t = texto_plano(h)
        pts = {"titular": bool(re.search(r"(?i)<h1", h)), "botón": bool(re.search(r"(?i)<(a|button)[^>]*(class=[\"'][^\"']*(btn|button|cta)|role=[\"']button)", h)),
               "prueba (datos/cifras)": len(re.findall(r"\d", t)) > 40, "preguntas frecuentes": bool(re.search(r"(?i)faq|preguntas frecuentes|frequently asked", h)),
               "contacto": EMAIL.lower() in h.lower() or "contact" in h.lower(), "aviso": bool(re.search(r"(?i)aviso|disclaimer|informativ|not financial|no es asesor|responsible|responsable|afiliaci|affiliate", h)),
               "móvil": "viewport" in h, "compartir": "og:image" in h}
        res.append((round(100 * sum(pts.values()) / len(pts)), rel, [k for k, v in pts.items() if not v]))
    res.sort()
    cuerpo = "## Páginas clave (peor primero)\n" + "\n".join("- %s: %d/100 — falta: %s" % (r, s, ", ".join(f) or "nada") for s, r, f in res)
    _pieza(ctx, "cro_paginas", "CRO: puntuación de páginas clave", cuerpo)
    return {"estado": "ok", "resumen": "%d páginas clave puntuadas; la más floja: %s (%s/100)" % (len(res), res[0][1] if res else "-", res[0][0] if res else "-"),
            "acciones": ["Mejorar %s: falta %s" % (res[0][1], ", ".join(res[0][2][:3]))] if res and res[0][2] else [], "metricas": {r: s for s, r, _ in res}}


@motor("cta_variantes", R["conv"], "Propone variantes de titular y botón para las páginas clave (pruebas A/B honestas, sin urgencia falsa) a partir del texto real actual", "titulares actuales del repo", "semanal", ventas=True)
def cta_variantes(ctx):
    bl = []
    for rel in CFG.get("KEY_PAGES", ["index.html"])[:4]:
        h = ctx.leer(rel)
        m = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", h or "")
        act = texto_plano(m.group(1)) if m else titulo_de(h or "")
        if not act:
            continue
        bl.append("### %s\nActual: «%s»\n- B (beneficio concreto): %s\n- C (pregunta): %s\n- D (dato): %s\nBotón: «%s» / «%s» / «%s»" % (
            rel, act, CFG.get("VAR_B", "Todo lo que necesitas saber, con datos reales"), "¿Y si pudieras comprobarlo tú mismo?", CFG.get("VAR_D", "Datos del día, abiertos y comprobables"),
            CFG.get("CTA_TXT", "Empezar gratis"), "Ver cómo funciona", "Ver los datos de hoy"))
    _pieza(ctx, "cta_variantes", "Variantes de titulares y botones", "\n\n".join(bl) or "Sin titulares que analizar hoy.")
    return {"resumen": "Variantes para %d páginas clave" % len(bl), "acciones": []}


if not CFG.get("PLAN"):  # sin plan de pago propio no hay precio que proponer: el motor no se registra (no cuenta como motor)
    MOTORES[:] = [m for m in MOTORES if m["id"] != "pricing_propuesta"]
