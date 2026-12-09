# -*- coding: utf-8 -*-
"""Motores propios de SportEVLab: miden los modelos con honestidad y vigilan el juego responsable y la publicidad de apuestas.
Todo sale de los datos de ESTE repositorio. Nada promete ganar; nada se publica sin el veto «No publicar»."""
import glob
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from base import HOY, claims_ok, esc, motor, rotar, texto_plano
from perfil import AVISO_JUEGO, CFG, EMAIL, R, SITE


def _hist(ctx):
    return (ctx.json("data/historial.json", {}) or {}).get("predicciones", [])


def _resueltas(ctx):
    out = []
    for p in _hist(ctx):
        r = p.get("resultado")
        if r in ("1", "X", "2") and p.get("p_local") is not None:
            pr = {"1": p["p_local"], "X": p.get("p_empate", 0), "2": p.get("p_visitante", 0)}
            fav = max(pr, key=pr.get)
            out.append((pr[fav], fav == r, p))
    return out


@motor("calibracion_probabilidades", R["dat"], "Comprueba que «60 %» acierta de verdad cerca del 60 %: agrupa los pronósticos de fútbol resueltos por probabilidad del favorito y compara con lo que ocurrió", "data/historial.json", ventas=True)
def calibracion_probabilidades(ctx):
    res = _resueltas(ctx)
    tramos = [(0.0, 0.40), (0.40, 0.50), (0.50, 0.60), (0.60, 0.70), (0.70, 1.01)]
    filas = []
    for a, b in tramos:
        g = [ok for p, ok, _ in res if a <= p < b]
        if g:
            filas.append({"tramo": "%d-%d %%" % (a * 100, min(100, b * 100)), "n": len(g), "acierto": round(sum(g) / len(g), 3), "esperado": round(sum(p for p, _, _ in res if a <= p < b) / len(g), 3)})
    desvio = max((abs(f["acierto"] - f["esperado"]) for f in filas if f["n"] >= 20), default=0)
    return {"estado": "ok" if desvio < 0.10 else "aviso", "resumen": "%d pronósticos resueltos · mayor desvío entre lo esperado y lo acertado (tramos con n≥20): %.0f puntos" % (len(res), desvio * 100), "detalle": filas,
            "acciones": ["Recalibrar el modelo: el tramo se desvía %.0f puntos" % (desvio * 100)] if desvio >= 0.10 else []}


@motor("brier_vs_azar", R["dat"], "Compara el error (Brier) de cada liga contra el azar y contra «siempre el local»; si no gana al azar, se dice en público", "data/backtest.json", ventas=True)
def brier_vs_azar(ctx):
    b = ctx.json("data/backtest.json", {}) or {}
    t = b.get("total", {})
    ligas = b.get("ligas", {})
    peor = [(k, v.get("brier")) for k, v in ligas.items() if isinstance(v, dict) and v.get("brier") and v.get("brier") >= t.get("brier_azar", 9)]
    return {"estado": "ok" if not peor else "aviso", "resumen": "Brier del modelo %s frente al azar %s · acierto %.1f %% frente a «siempre local» %.1f %% · ligas que no superan al azar: %d" % (
        t.get("brier"), t.get("brier_azar"), 100 * t.get("acierto", 0), 100 * t.get("siempre_local", 0), len(peor)), "detalle": peor,
        "acciones": ["Avisar en la página de %s: el modelo no supera al azar" % peor[0][0]] if peor else []}


@motor("acierto_directo_ligas", R["dat"], "Lee el acierto en directo de los 26 modelos y marca los de muestra pequeña (<30) para que la web no presuma de cifras sin base", "data/panel.json", ventas=True)
def acierto_directo_ligas(ctx):
    ms = (ctx.json("data/panel.json", {}) or {}).get("motores", [])
    chicos = [(m["nombre"], m.get("directo", {}).get("resueltas")) for m in ms if m.get("directo", {}).get("resueltas") is not None and m["directo"]["resueltas"] < 30]
    buenos = sorted(((m["directo"]["acierto"], m["nombre"], m["directo"]["resueltas"]) for m in ms if m.get("directo", {}).get("resueltas", 0) >= 30), reverse=True)
    return {"resumen": "%d modelos con balance en directo · %d con muestra menor de 30 (no presumir) · mejor con muestra válida: %s" % (len(ms), len(chicos), ("%s %.1f %% (n=%d)" % (buenos[0][1], 100 * buenos[0][0], buenos[0][2])) if buenos else "ninguno"),
            "detalle": {"muestra_pequena": chicos}, "acciones": ["No usar en publicaciones el acierto de: " + ", ".join(n for n, _ in chicos[:3])] if chicos else []}


@motor("resultados_pendientes", R["dat"], "Busca partidos jugados hace más de 2 días sin resultado guardado (el balance público sería incompleto)", "data/*historial.json", ventas=False)
def resultados_pendientes(ctx):
    ahora = datetime.now(timezone.utc)
    pend = Counter()
    for f in glob.glob(ctx.ruta("data", "*historial.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        lista = d.get("predicciones", []) if isinstance(d, dict) else d
        for p in lista:
            fe = p.get("fecha") or ""
            try:
                t = datetime.fromisoformat(fe.replace("Z", "+00:00"))
            except ValueError:
                continue
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
            if (ahora - t) > timedelta(days=2) and not p.get("resultado"):
                pend[os.path.basename(f)] += 1
    return {"estado": "ok" if sum(pend.values()) < 10 else "aviso", "resumen": "%d partidos sin resultado tras 2 días en %d archivos" % (sum(pend.values()), len(pend)), "detalle": pend.most_common(8),
            "acciones": ["Revisar por qué %s acumula %d sin resultado" % pend.most_common(1)[0]] if pend else []}


@motor("valor_roi_honesto", R["cump"], "Lee el resultado de las «apuestas de valor» simuladas y obliga a mostrarlo completo (ROI negativo incluido) con el tamaño de la muestra", "data/valor.json", ventas=True)
def valor_roi_honesto(ctx):
    v = ctx.json("data/valor.json", {}) or {}
    n, roi = v.get("apuestas", 0), v.get("roi", 0)
    return {"estado": "aviso" if roi < 0 else "ok", "resumen": "Apuestas de valor simuladas: %s · ganadas %s · ROI %.0f %% · muestra %s" % (n, v.get("ganadas"), 100 * roi, "pequeña (no concluyente)" if n < 100 else "media"),
            "acciones": ["No mostrar «valor» como argumento de venta: el ROI simulado es %.0f %%" % (100 * roi)] if roi < 0 else [],
            "dueno": ["Decidir si se oculta el apartado «valor» hasta que el ROI simulado sea positivo con muestra de 100+"] if roi < 0 and n >= 30 else []}


@motor("revision_borradores", R["cump"], "Pasa por el filtro de lenguaje de apuestas todos los borradores de propuestas y la cola de publicaciones antes de que nadie los apruebe", "propuestas/ + data/cola_publicaciones.json", ventas=False)
def revision_borradores(ctx):
    mal = []
    textos = {os.path.relpath(f, ctx.root): open(f, encoding="utf-8", errors="ignore").read() for f in glob.glob(ctx.ruta("propuestas", "*.md"))}
    textos["data/cola_publicaciones.json"] = ctx.leer("data/cola_publicaciones.json")
    for rel, t in textos.items():
        if rel.endswith("evolucion.md"):
            continue
        ok, lista = claims_ok(t)
        for rx in CFG["CLAIMS_EXTRA"]:
            for m in re.finditer(rx, t, re.I):
                if not re.search(r"(?i)\b(no|not|never|nunca|sin|without|prohib|evita)\b", t[max(0, m.start() - 60):m.start()]):
                    ok = False
                    lista = list(lista) + [m.group(0)]
        if not ok:
            mal.append((rel, sorted(set(lista))[:3]))
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d borradores/colas revisados · %d con lenguaje de apuestas prohibido" % (len(textos), len(mal)), "detalle": mal, "acciones": ["Reescribir %s: %s" % mal[0]] if mal else []}


@motor("juego_responsable_avisos", R["cump"], "Comprueba que cada página con pronósticos tenga el aviso 18+/21+, la ayuda de España (jugarbien) y la de EE. UU. (1-800-GAMBLER)", "HTML del repo", ventas=False)
def juego_responsable_avisos(ctx):
    falta = []
    for rel, h in ctx.paginas().items():
        if not rel.startswith(("picks/", "pronosticos/", "futbol", "tenis", "premium", "index", "estadisticas", "valor", "carreras", "equipos", "records")):
            continue
        t = h.lower()
        f = [n for n, rx in (("edad 18+/21+", r"18\+|21\+"), ("ayuda España", r"jugarbien|900 200 225|fad"), ("ayuda EE. UU.", r"1-800-gambler|ncpgambling")) if not re.search(rx, t)]
        # la ayuda del otro país solo se exige en la página del otro país
        if rel.startswith("pronosticos/"):
            f = [x for x in f if x != "ayuda EE. UU."]
        if rel.startswith("picks/"):
            f = [x for x in f if x != "ayuda España"]
        if f:
            falta.append((rel, f))
    return {"estado": "ok" if not falta else "aviso", "resumen": "%d páginas con avisos de juego responsable incompletos" % len(falta), "detalle": falta[:20], "acciones": ["Completar aviso en %s: %s" % (falta[0][0], ", ".join(falta[0][1]))] if falta else [],
            "dueno": ["Añadir los avisos de juego responsable que faltan en %d páginas" % len(falta)] if len(falta) > 5 else []}


@motor("publicidad_normas", R["cump"], "Vigila las normas de publicidad de juego: sin enlaces a casas de apuestas con bonos, sin lenguaje dirigido a menores y con aviso de afiliación si algún día hubiera enlaces", "HTML del repo", ventas=False)
def publicidad_normas(ctx):
    casas = r"bet365|bwin|codere|william ?hill|draftkings|fanduel|betmgm|caesars|pointsbet|betway|unibet|pokerstars|sportium|1xbet|leovegas|betfair|888sport|marca ?apuestas|paf|kirolbet|retabet|yaass"
    enl, menores = [], []
    for rel, h in ctx.paginas().items():
        for m in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>', h):
            if re.search(casas, m.group(1), re.I) and "sponsored" not in m.group(0).lower():
                enl.append((rel, m.group(1)[:60]))
        if re.search(r"(?i)\b(para (ni[ñn]os|menores|adolescentes)|for kids|under 18|menor de edad)\b", texto_plano(h)) and not re.search(r"(?i)prohibid|no (es|está) (apto|permitido)|only for adults|solo (para )?mayores", h):
            menores.append(rel)
    return {"estado": "ok" if not enl and not menores else "aviso", "resumen": "%d enlaces a casas de apuestas sin rel=sponsored · %d páginas con lenguaje dirigido a menores" % (len(enl), len(menores)),
            "detalle": {"enlaces": enl[:15], "menores": menores[:10]}, "acciones": ["Marcar o retirar el enlace a casa de apuestas en %s" % enl[0][0]] if enl else []}


@motor("afiliacion_casas_riesgo", R["crec"], "Evalúa (SOLO PROPUESTA) la afiliación con casas de apuestas: riesgos legales por país y alternativas de ingresos sin apuestas; recomienda no activarla sin asesoría", "normas y datos propios", "mensual", ventas=True)
def afiliacion_casas_riesgo(ctx):
    cuerpo = ("## Evaluación de afiliación con casas de apuestas (propuesta; nada se activa)\n"
              "**España:** la publicidad y promoción de juego está restringida por el Real Decreto 958/2020 (comunicaciones comerciales de juego): limita bonos, patrocinios y mensajes en redes y exige operador con licencia de la DGOJ; "
              "los afiliados también están sujetos a normas. **EE. UU.:** depende de cada estado (licencias de afiliado en varios estados; edad 21+; textos obligatorios de ayuda).\n"
              "**Riesgos:** sanciones, pérdida de cuentas de Meta/TikTok/Pinterest (políticas de juego), y daño a la credibilidad de un sitio que publica sus fallos.\n"
              "**Recomendación del equipo:** NO activar. Alternativas sin apuestas: Premium (hoy 5 €/mes), guía PDF «cómo leer cuotas y probabilidades», licencias de datos deportivos a creadores, publicidad de herramientas deportivas no de juego.\n"
              "**Si algún día se decide:** asesoría legal por país, solo operadores con licencia, aviso visible de afiliación, rel=sponsored, +18/+21 y ayuda, y sin bonos en redes.")
    ctx.propuesta("afiliacion_casas_riesgo", "Afiliación con casas de apuestas: riesgos y alternativas", cuerpo, tipo="análisis de riesgo")
    return {"resumen": "Análisis de riesgo: recomendación NO activar afiliación de apuestas; 4 alternativas de ingresos", "dueno": ["Confirmar que NO se abre afiliación con casas de apuestas (propuestas/afiliacion_casas_riesgo.md)"]}


@motor("picks_frescura", R["seo"], "Mide la edad de las páginas de picks y pronósticos frente a los datos de partidos (una página «hoy» con datos viejos pierde confianza)", "picks/ + pronosticos/ + data/panel.json", ventas=True)
def picks_frescura(ctx):
    g = (ctx.json("data/panel.json", {}) or {}).get("actualizado", "")
    paginas = [r for r in ctx.paginas() if r.startswith(("picks/", "pronosticos/")) and not r.endswith("index.html")]
    fechas = []
    for r in paginas:
        m = re.search(r"(20\d\d-\d\d-\d\d)", ctx.paginas()[r])
        if m:
            fechas.append((m.group(1), r))
    viejas = [r for f, r in fechas if f < (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")]
    return {"estado": "ok" if len(viejas) < 3 else "aviso", "resumen": "%d páginas de picks/pronósticos · %d con fecha visible de hace más de 3 días · panel actualizado %s" % (len(paginas), len(viejas), g), "detalle": viejas[:10]}


@motor("cuotas_cobertura", R["dat"], "Cuenta cuántos partidos tienen cuota, cuántas casas hay por partido y qué porcentaje tiene valor marcado", "data/cuotas.json", ventas=True)
def cuotas_cobertura(ctx):
    p = (ctx.json("data/cuotas.json", {}) or {}).get("partidos", {})
    casas = [v.get("casas", 0) for v in p.values()]
    valor = sum(1 for v in p.values() if v.get("valor"))
    return {"resumen": "%d partidos con cuota · media %.1f casas por partido · %d con valor marcado" % (len(p), sum(casas) / max(1, len(casas)), valor), "metricas": {"partidos": len(p), "con_valor": valor}}


@motor("mejor_cuota_ejemplos", R["ed"], "Escribe un ejemplo EDUCATIVO diario de probabilidad frente a cuota (cómo se convierte una cuota en probabilidad) con un partido real y el aviso de juego responsable", "data/cuotas.json + predicciones.json", ventas=True)
def mejor_cuota_ejemplos(ctx):
    pr = {str(p["id"]): p for p in (ctx.json("data/predicciones.json", {}) or {}).get("predicciones", [])}
    cu = (ctx.json("data/cuotas.json", {}) or {}).get("partidos", {})
    for pid, c in cu.items():
        p = pr.get(pid)
        if p and c.get("mejor", {}).get("1"):
            c1 = c["mejor"]["1"]["c"]
            cuerpo = ("## Ejemplo educativo\n%s vs %s: la mejor cuota encontrada para el local es %.2f. Una cuota de %.2f equivale a una probabilidad implícita de %.1f %% (1/cuota). Nuestro modelo estima %.1f %%. "
                      "Si ambas difieren, no significa que haya valor: el modelo puede equivocarse. Medimos su acierto en público.\n\n%s") % (p["local"], p["visitante"], c1, c1, 100 / c1, 100 * p["p_local"], AVISO_JUEGO)
            ctx.propuesta("mejor_cuota_ejemplos", "Ejemplo educativo de cuota vs probabilidad", cuerpo, tipo="borrador educativo")
            return {"resumen": "Ejemplo educativo: %s vs %s (cuota %.2f ↔ %.1f %%)" % (p["local"], p["visitante"], c1, 100 / c1), "acciones": ["Usar el ejemplo educativo en el diario de hoy"]}
    return {"resumen": "Hoy no hay partido con cuota y probabilidad para el ejemplo"}


@motor("paginas_equipo_propuesta", R["seo"], "Propone páginas «<equipo> predictions» para los equipos con más partidos en los datos de NFL, NBA y NHL, con el balance público del modelo", "data/equipos_*_historial.json", ventas=True)
def paginas_equipo_propuesta(ctx):
    c = Counter()
    for dep in ("nba", "nfl", "nhl"):
        d = ctx.json("data/equipos_%s_historial.json" % dep, {}) or {}
        for p in d.get("predicciones", []):
            c[(dep, p.get("local"))] += 1
            c[(dep, p.get("visitante"))] += 1
    top = c.most_common(12)
    return {"resumen": "Equipos con más datos: %s" % ", ".join("%s (%s) %d" % (e, d.upper(), n) for (d, e), n in top[:4]), "detalle": top,
            "acciones": ["Crear página «%s predictions» (%s)" % (top[0][0][1], top[0][0][0].upper())] if top else []}


@motor("paginas_partido_grande", R["seo"], "Convierte el calendario de grandes eventos (Super Bowl, March Madness, Mundial…) en páginas de evento con el modelo y el balance, creadas con tiempo", "calendario del sector", ventas=True)
def paginas_partido_grande(ctx):
    hoy = datetime.now(timezone.utc).date()
    prox = []
    for mmdd, nombre, idea in CFG["CALENDARIO"]:
        m, d = [int(x) for x in mmdd.split("-")]
        f = datetime(hoy.year, m, d).date()
        if f < hoy:
            f = datetime(hoy.year + 1, m, d).date()
        prox.append(((f - hoy).days, nombre, idea))
    prox.sort()
    return {"resumen": "Próximos eventos grandes: %s" % ", ".join("%s (%dd)" % (n, d) for d, n, _ in prox[:3]), "acciones": ["Crear página del evento «%s» (%s)" % (prox[0][1], prox[0][2])] if prox and prox[0][0] <= 60 else []}


@motor("ligas_en_temporada", R["ed"], "Mira qué ligas tienen partidos próximos y cuáles están fuera de temporada, para empujar solo contenido que tenga datos vivos", "data/panel.json", ventas=True)
def ligas_en_temporada(ctx):
    ms = (ctx.json("data/panel.json", {}) or {}).get("motores", [])
    vivas = [(m["nombre"], m.get("proximos", 0)) for m in ms if m.get("proximos", 0) > 0]
    muertas = [m["nombre"] for m in ms if m.get("proximos", 0) == 0]
    vivas.sort(key=lambda x: -x[1])
    return {"resumen": "%d ligas con partidos próximos (más: %s) · %d fuera de temporada" % (len(vivas), ", ".join("%s %d" % x for x in vivas[:3]), len(muertas)), "detalle": {"vivas": vivas, "fuera": muertas},
            "acciones": ["Priorizar contenido de " + vivas[0][0]] if vivas else []}


@motor("embudo_premium", R["ventas"], "Comprueba el embudo Premium: enlace de pago, canales de Telegram, bot y socios contados (sin tocar Stripe)", "data/premium.json", ventas=True)
def embudo_premium(ctx):
    p = ctx.json("data/premium.json", {}) or {}
    falta = [k for k in ("enlace_pago", "plink", "portal", "canal_es", "canal_en", "bot") if not p.get(k)]
    return {"estado": "ok" if not falta else "aviso", "resumen": "Premium %s · socios %s · piezas que faltan: %s" % ("activo" if p.get("activo") else "inactivo", p.get("socios"), ", ".join(falta) or "ninguna"),
            "acciones": ["Completar " + falta[0]] if falta else [], "metricas": {"socios": p.get("socios", 0)}}


@motor("retencion_socios", R["ventas"], "Prepara los mensajes de retención y de baja amable para socios Premium (día 7, día 25 y encuesta de cancelación); SOLO borrador", "datos propios", "mensual", ventas=True)
def retencion_socios(ctx):
    cuerpo = ("## Retención de Premium (borrador; no se envía solo)\n- Día 7: «¿Cómo vas? Aquí tienes cómo leer el balance de tu primera semana.» + límite de gasto recomendado (juego responsable).\n"
              "- Día 25: resumen del mes: aciertos Y fallos de los modelos que sigues + «puedes cancelar cuando quieras desde el portal».\n- Baja: una sola pregunta («¿qué faltó?») y puerta abierta.\n\n%s") % AVISO_JUEGO
    ctx.propuesta("retencion_socios", "Retención de socios Premium", cuerpo, tipo="borrador de ventas")
    return {"resumen": "3 mensajes de retención y baja amable preparados", "acciones": []}


@motor("balance_transparente", R["red"], "Redacta el post semanal «nuestro balance» con aciertos Y fallos de los modelos con muestra válida (la transparencia es el argumento de venta)", "data/panel.json", "semanal", ventas=True)
def balance_transparente(ctx):
    ms = [m for m in (ctx.json("data/panel.json", {}) or {}).get("motores", []) if m.get("directo", {}).get("resueltas", 0) >= 30]
    ms.sort(key=lambda m: -m["directo"]["acierto"])
    cuerpo = "## Balance público de la semana\n" + "\n".join("- %s: %.1f %% de acierto en %d pronósticos resueltos (fallamos el %.1f %%)." % (m["nombre"], 100 * m["directo"]["acierto"], m["directo"]["resueltas"], 100 * (1 - m["directo"]["acierto"])) for m in ms[:8]) + \
        "\n\nNo es una garantía ni un consejo de apuestas.\n" + AVISO_JUEGO
    ctx.propuesta("balance_transparente", "Post semanal: balance público", cuerpo, tipo="borrador de ventas")
    return {"resumen": "Balance con %d modelos de muestra válida" % len(ms), "acciones": ["Aprobar el post de balance semanal (aviso «No publicar»)"] if ms else []}


@motor("noticias_calidad", R["ed"], "Revisa las noticias deportivas guardadas: duplicados, fuentes, idiomas y titulares con lenguaje de apuestas", "data/noticias.json", ventas=False)
def noticias_calidad(ctx):
    n = ctx.json("data/noticias.json", {}) or {}
    todo = (n.get("es") or []) + (n.get("en") or [])
    dup = len(todo) - len({re.sub(r"\W+", "", x.get("t", "").lower())[:60] for x in todo})
    malos = [x["t"][:60] for x in todo if re.search(r"(?i)apuesta segura|sure bet|bono de bienvenida|free bet", x.get("t", ""))]
    return {"estado": "ok" if dup < 6 and not malos else "aviso", "resumen": "%d noticias · %d duplicadas · %d con lenguaje de apuestas" % (len(todo), dup, len(malos)), "detalle": malos}


@motor("records_contenido", R["ed"], "Convierte los récords y rachas de cada liga en datos curiosos para redes y páginas (contenido de bajo riesgo que atrae búsquedas)", "data/records.json", ventas=True)
def records_contenido(ctx):
    cs = (ctx.json("data/records.json", {}) or {}).get("competiciones", [])
    cuerpo = "## Curiosidades de récords (fuente: histórico propio)\n" + "\n".join("- %s: %s partidos analizados (%s a %s). Racha: %s" % (c.get("nombre"), c.get("partidos"), c.get("desde"), c.get("hasta"), c.get("racha")) for c in cs[:8]) + "\n\n" + AVISO_JUEGO
    ctx.propuesta("records_contenido", "Récords y rachas para contenido", cuerpo, tipo="borrador de ventas")
    return {"resumen": "%d competiciones con récords listos para contenido" % len(cs), "acciones": []}


@motor("carreras_calendario", R["ed"], "Lista las próximas carreras de F1, MotoGP, NASCAR y golf con datos y propone la página de previa de cada una", "data/carreras_*.json", ventas=True)
def carreras_calendario(ctx):
    prox = []
    for f in sorted(glob.glob(ctx.ruta("data", "carreras_*.json"))):
        if f.endswith(("_historial.json", "_resultados.json")):
            continue
        try:
            d = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        if d.get("proximo"):
            prox.append((d.get("nombre", os.path.basename(f)), str(d["proximo"])[:60]))
    return {"resumen": "%d series con próxima carrera: %s" % (len(prox), ", ".join(n for n, _ in prox[:4]) or "ninguna (fuera de temporada)"), "detalle": prox,
            "acciones": ["Publicar la previa de %s" % prox[0][0]] if prox else []}


@motor("tenis_cobertura", R["dat"], "Controla el modelo de tenis: torneos activos, predicciones, días desde los últimos datos y balance en directo", "data/tenis.json", ventas=False)
def tenis_cobertura(ctx):
    t = ctx.json("data/tenis.json", {}) or {}
    d = t.get("directo", {})
    return {"estado": "ok" if (t.get("dias_desde_datos") or 0) < 10 else "aviso", "resumen": "Tenis: %d torneos · %d predicciones · datos de hace %s días · balance %.1f %% sobre %s resueltas (muestra %s)" % (
        len(t.get("torneos", [])), len(t.get("predicciones", [])), t.get("dias_desde_datos"), 100 * d.get("acierto", 0), d.get("resueltas"), "pequeña" if (d.get("resueltas") or 0) < 30 else "válida")}


@motor("laboratorio_variante", R["dat"], "Compara la mejor variante del laboratorio con la configuración activa del motor de fútbol y avisa si merece cambiarla (con muestra de validación)", "data/laboratorio.json + motor_futbol.json", ventas=False)
def laboratorio_variante(ctx):
    lab = ctx.json("data/laboratorio.json", {}) or {}
    v = sorted(lab.get("variantes", []), key=lambda x: x.get("valid_brier", 9))
    mejor = v[0] if v else {}
    base = next((x for x in lab.get("variantes", []) if x.get("clave") == lab.get("base")), {})
    mej = (base.get("valid_brier", 0) - mejor.get("valid_brier", 0)) if base and mejor else 0
    return {"resumen": "Mejor variante: %s (Brier de validación %s, n=%s) · mejora frente a la base: %.4f" % (mejor.get("nombre"), mejor.get("valid_brier"), mejor.get("n"), mej),
            "acciones": ["Estudiar cambiar a la variante «%s» (mejora %.4f)" % (mejor.get("nombre"), mej)] if mej > 0.01 else []}


@motor("deriva_backtest_directo", R["dat"], "Compara el acierto de prueba con el acierto en directo de cada modelo y avisa de las desviaciones grandes (sobreajuste)", "data/panel.json", ventas=False)
def deriva_backtest_directo(ctx):
    desv = []
    for m in (ctx.json("data/panel.json", {}) or {}).get("motores", []):
        p, d = m.get("prueba") or {}, m.get("directo") or {}
        if p.get("acierto") and d.get("resueltas", 0) >= 30 and abs(p["acierto"] - d["acierto"]) > 0.08:
            desv.append((m["nombre"], round(p["acierto"], 3), round(d["acierto"], 3), d["resueltas"]))
    return {"estado": "ok" if not desv else "aviso", "resumen": "%d modelos con diferencia de más de 8 puntos entre prueba y directo" % len(desv), "detalle": desv,
            "acciones": ["Revisar posible sobreajuste en %s (prueba %.1f %% vs directo %.1f %%)" % (desv[0][0], 100 * desv[0][1], 100 * desv[0][2])] if desv else []}


@motor("revision_lectura", R["ing"], "Lee el informe de revisión de la web y lo convierte en acciones ordenadas (errores primero, fuera de temporada aparte)", "data/revision.json", ventas=False)
def revision_lectura(ctx):
    r = ctx.json("data/revision.json", {}) or {}
    fuera = [a for a in r.get("avisos", []) if "fuera de temporada" in a]
    reales = [a for a in r.get("avisos", []) if a not in fuera]
    return {"estado": "ok" if not r.get("errores") else "aviso", "resumen": "Revisión del %s: %d errores · %d avisos reales · %d de fuera de temporada" % (r.get("fecha"), len(r.get("errores", [])), len(reales), len(fuera)),
            "acciones": reales[:2] + (r.get("errores") or [])[:1]}


@motor("horarios_usa", R["seo"], "Comprueba que las páginas en inglés muestren las horas en zona de EE. UU. (ET/PT) y las cuotas en formato americano (moneyline), que es lo que busca ese público", "picks/*.html", ventas=True)
def horarios_usa(ctx):
    pgs = [(r, h) for r, h in ctx.paginas().items() if r.startswith("picks/") and not r.endswith("index.html")]
    sin_et = [r for r, h in pgs if not re.search(r"\b(ET|EST|EDT|PT|PST|PDT)\b", h)]
    sin_ml = [r for r, h in pgs if not re.search(r"(?i)moneyline|[+-]\d{3}\b", h)]
    return {"estado": "ok" if len(sin_et) < 3 and len(sin_ml) < 3 else "aviso", "resumen": "%d páginas de picks · %d sin hora ET/PT · %d sin cuota americana" % (len(pgs), len(sin_et), len(sin_ml)),
            "acciones": ["Mostrar hora ET y moneyline en %s" % (sin_et or sin_ml)[0]] if sin_et or sin_ml else []}


@motor("diario_seo", R["seo"], "Controla el diario: páginas por día, paridad ES/EN y fechas seguidas (huecos en el calendario del diario)", "diario/ + diario/en/", ventas=True)
def diario_seo(ctx):
    es = sorted(re.findall(r"(\d{4}-\d\d-\d\d)", " ".join(r for r in ctx.paginas() if r.startswith("diario/") and not r.startswith("diario/en/"))))
    en = sorted(re.findall(r"(\d{4}-\d\d-\d\d)", " ".join(r for r in ctx.paginas() if r.startswith("diario/en/"))))
    sin_en = sorted(set(es) - set(en))
    huecos = []
    for a, b in zip(es, es[1:]):
        if (datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days > 1:
            huecos.append((a, b))
    return {"estado": "ok" if len(sin_en) < 3 else "aviso", "resumen": "%d páginas ES · %d EN · %d sin par EN · %d huecos en las fechas" % (len(es), len(en), len(sin_en), len(huecos)), "detalle": {"sin_en": sin_en[:10], "huecos": huecos[:10]},
            "acciones": ["Crear versión EN del diario de " + sin_en[0]] if sin_en else []}


@motor("viralidad_lectura", R["red"], "Traduce lo que mide la viralidad (gancho, formato, hora, pregunta) en la recomendación de publicación de hoy", "data/viralidad.json", ventas=True)
def viralidad_lectura(ctx):
    v = ctx.json("data/viralidad.json", {}) or {}
    return {"resumen": "Viralidad: modo %s · %s publicaciones medidas · recomendación de hoy: %s" % (v.get("modo"), v.get("publicaciones_medidas"), v.get("recomendacion_hoy") or "ninguna todavía"), "acciones": []}


@motor("mantenimiento_lectura", R["ing"], "Lee el historial de mantenimiento y avisa si los arreglos automáticos crecen (señal de algo roto de fondo)", "data/mantenimiento.json", ventas=False)
def mantenimiento_lectura(ctx):
    m = ctx.json("data/mantenimiento.json", {}) or {}
    h = m.get("historial", [])[-7:]
    total = sum(x.get("arreglos", 0) for x in h)
    return {"estado": "ok" if total < 15 else "aviso", "resumen": "Mantenimiento: %d arreglos en 7 días · %d pendientes ahora" % (total, len(m.get("pendientes", []))), "acciones": ["Mirar qué se rompe una y otra vez: %d arreglos en 7 días" % total] if total >= 15 else []}


@motor("telegram_crecimiento_plan", R["email"], "Plan semanal de 7 mensajes para los canales de Telegram ES/EN con el dato del día, el balance y el aviso de juego responsable (borrador con veto)", "data/predicciones.json + panel.json", "semanal", ventas=True)
def telegram_crecimiento_plan(ctx):
    from perfil import TEMAS
    ts = rotar(TEMAS(ctx), 7)
    cuerpo = "## 7 mensajes de la semana\n" + "\n".join("%d. %s — %s. Más en %s\n   %s" % (i + 1, t["t"], t["d"], SITE + t["u"], AVISO_JUEGO) for i, t in enumerate(ts))
    ctx.propuesta("telegram_crecimiento_plan", "Telegram: plan semanal del canal", cuerpo, tipo="borrador de ventas")
    return {"resumen": "7 mensajes de canal preparados (con aviso 18+/21+)", "acciones": []}
