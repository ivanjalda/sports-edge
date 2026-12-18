# -*- coding: utf-8 -*-
"""SportEVLab - MOTOR DE MEJORA DIARIA (solo libreria estandar).

Cada dia hace crecer la web sin que nadie toque nada:
  1. Crea una pagina nueva "Pronosticos de hoy" (diario/AAAA-MM-DD.html) con los favoritos del dia,
     los resultados de ayer y el acierto en directo. Es contenido nuevo cada dia para Google y Bing,
     con el logo y con la invitacion a Premium.
  2. Rehace el indice del diario (diario/index.html) con todas las paginas.
  2b. Lo mismo en ingles para el cliente de EE. UU. (diario/en/AAAA-MM-DD.html y diario/en/index.html):
     horas de la costa este (ET), cuotas americanas, aviso 21+ y 1-800-GAMBLER, enlaces a las paginas
     de busqueda en ingles (picks/) y hreflang entre las dos versiones.
  3. Rehace el mapa del sitio (sitemap.xml) con todas las paginas y su fecha.
  4. Avisa a Bing, Yandex y Seznam (IndexNow, gratis) de las paginas nuevas o cambiadas para que
     las indexen en minutos y no en semanas.
  5. Deja un informe en data/mejora.json que se ve en "Mi cuenta -> Panel"."""
import glob
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telegram as T  # noqa: E402  (reutiliza la lectura de pronosticos del resumen de Telegram)

WEB = "https://sportevlab.com/"
DIR = "diario"
INFORME = os.path.join("data", "mejora.json")
CLAVE_INDEXNOW = "5e7a1c94b3d24f8e9a6c0d2f71b8e4a3"   # publica por diseno: es el archivo de la raiz con este nombre
AHORA = datetime.now(timezone.utc)
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Europe/Madrid")
except Exception:
    TZ = timezone(timedelta(hours=1))
HOY = AHORA.astimezone(TZ)
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
NOM = {"futbol": "Fútbol", "tenis": "Tenis", "baloncesto": "Baloncesto", "hockey": "Hockey",
       "americano": "Fútbol americano", "mma": "MMA", "beisbol": "Béisbol", "voleibol": "Voleibol",
       "rugby": "Rugby", "esports": "Esports"}
IC = {"futbol": "⚽", "tenis": "🎾", "baloncesto": "🏀", "hockey": "🏒", "americano": "🏈", "mma": "🥋",
      "beisbol": "⚾", "voleibol": "🏐", "rugby": "🏉", "esports": "🎮"}
PAG_DEP = {"futbol": "futbol.html", "tenis": "tenis.html"}
FREE = 8   # favoritos que se ven gratis en la pagina del dia


def pc(x):
    return ("%.0f %%" % (x * 100)) if x is not None else "—"


def fecha_larga(d):
    return "%s %d de %s de %d" % (DIAS[d.weekday()], d.day, MESES[d.month - 1], d.year)


def hora(s):
    f = T.fecha(s)
    return f.astimezone(TZ).strftime("%H:%M") if f else ""


def cuota(x):
    c = (x.get("cuota") or "").replace("<b>", "").replace("</b>", "")
    return escape(c.strip(" ·"))


CSS = """:root{--bg:#0b0f17;--card:#121826;--card2:#0f1522;--line:#1f2937;--txt:#e5e7eb;--mut:#8b95a7;--acc:#22c55e;--blue:#38bdf8;--gold:#e9b949}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6}
main{padding:22px 28px 10px}
.hero{background:radial-gradient(1200px 400px at 0% 0%,rgba(34,197,94,.13),transparent 60%),radial-gradient(900px 400px at 100% 100%,rgba(233,185,73,.12),transparent 60%),var(--card);border:1px solid var(--line);border-radius:18px;padding:30px 34px;display:flex;gap:26px;align-items:center}
.hero img{width:86px;height:86px;border-radius:18px;flex:none}
.tag{display:inline-block;background:rgba(56,189,248,.12);color:var(--blue);border:1px solid rgba(56,189,248,.3);border-radius:20px;padding:3px 12px;font-size:12.5px;font-weight:800;letter-spacing:.6px;text-transform:uppercase}
h1{font-size:34px;line-height:1.15;margin:10px 0 8px;letter-spacing:-.4px}
.lead{color:var(--mut);font-size:16.5px;margin:0}
h2{font-size:15px;text-transform:uppercase;letter-spacing:.8px;color:var(--blue);margin:28px 0 12px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.kpi .v{font-size:26px;font-weight:900}.kpi .k{color:var(--mut);font-size:13px}
table{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{padding:12px 16px;border-bottom:1px solid var(--line);text-align:left;font-size:15px}
th{background:var(--card2);color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.6px}
tr:last-child td{border-bottom:0}td.n{text-align:right;font-weight:800;color:var(--acc);white-space:nowrap}
td.h{color:var(--mut);white-space:nowrap}.lock td{color:var(--mut);filter:blur(3px);user-select:none}
.prem{margin:22px 0;background:linear-gradient(135deg,rgba(233,185,73,.16),rgba(34,197,94,.1));border:1px solid rgba(233,185,73,.4);border-radius:16px;padding:24px 28px;display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
.prem b{font-size:20px}.prem p{margin:4px 0 0;color:var(--mut)}
.btn{display:inline-block;border-radius:12px;padding:13px 22px;font-weight:800;text-decoration:none;background:var(--acc);color:#04130a}
.btn.g{background:var(--gold);color:#1a1300}
.deps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.deps a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--txt);text-decoration:none;font-weight:700}
.deps a:hover{border-color:var(--acc)}.deps a small{display:block;color:var(--mut);font-weight:500}
.lista{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
.lista a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--txt);text-decoration:none}
.lista a:hover{border-color:var(--acc)}.lista small{color:var(--mut)}
.aviso{color:var(--mut);font-size:13px;margin-top:22px}
footer{color:var(--mut);font-size:12px;padding:24px;text-align:center;border-top:1px solid var(--line);margin-top:30px}
@media(max-width:700px){main{padding:14px}.hero{flex-direction:column;align-items:flex-start;padding:22px}h1{font-size:27px}th,td{padding:8px;font-size:13px}td.h,td.n{white-space:normal}td,th{overflow-wrap:anywhere}th{font-size:10.5px;letter-spacing:0}table{table-layout:fixed}th:first-child{width:22%}th:last-child{width:22%}}"""


def cabeza(titulo, desc, url, extra=""):
    return """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>%(t)s</title>
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(u)s">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta name="theme-color" content="#0b0f17">
<meta property="og:type" content="article">
<meta property="og:site_name" content="SportEVLab">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta property="og:image" content="https://sportevlab.com/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
%(x)s<style>%(c)s</style>
</head>
<body>
<header id="top"></header>
<main>
""" % {"t": escape(titulo), "d": escape(desc), "u": url, "x": extra, "c": CSS}


PIE = """</main>
<footer id="foot">🔞 Solo para mayores de 18 años. Probabilidades estadísticas, no garantías. Juega con responsabilidad.</footer>
<script src="/nav.js"></script>
<script>
var lang="es";try{lang=localStorage.getItem("lang")||"es";}catch(e){}
function setLang(l){try{localStorage.setItem("lang",l)}catch(e){} lang=l; if(l==="en"){var a=document.querySelector('link[hreflang="en"]'); if(a){location.href=a.href;return;}} if(window.navRender) navRender(l,"diario");}
if(window.navRender) navRender(lang,"diario");
</script>
</body>
</html>
"""


def pagina_hoy():
    px = T.partidos(AHORA)
    res = T.resultados(AHORA)
    rec = T.record()
    cuenta = {}
    for x in px:
        cuenta[x["dep"]] = cuenta.get(x["dep"], 0) + 1
    # favoritos: maximo 3 por deporte para que haya variedad
    top, porDep = [], {}
    for x in sorted(px, key=lambda y: -y["prob"]):
        porDep[x["dep"]] = porDep.get(x["dep"], 0) + 1
        if porDep[x["dep"]] <= 3:
            top.append(x)
    resto = len(px) - min(len(top), FREE)
    nombre = HOY.strftime("%Y-%m-%d")
    url = WEB + DIR + "/" + nombre + ".html"
    titulo = "Pronósticos deportivos de hoy %s · SportEVLab" % HOY.strftime("%d/%m/%Y")
    deps_txt = ", ".join(NOM[d].lower() for d in cuenta) or "varios deportes"
    desc = ("Pronósticos para el %s: %d partidos analizados de %s. Favoritos con su probabilidad, "
            "resultados de ayer y acierto real publicado." % (fecha_larga(HOY), len(px), deps_txt))[:300]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
          "datePublished": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"), "dateModified": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"),
          "inLanguage": "es", "mainEntityOfPage": url, "image": WEB + "img/og-image.jpg",
          "author": {"@type": "Organization", "name": "SportEVLab", "url": WEB},
          "publisher": {"@type": "Organization", "name": "SportEVLab", "logo": {"@type": "ImageObject", "url": WEB + "img/favicon-512.png"}}}
    h = [cabeza(titulo, desc, url, hreflang(nombre) + '<script type="application/ld+json">%s</script>\n' % json.dumps(ld, ensure_ascii=False))]
    h.append('<section class="hero"><img src="/img/favicon-512.png" alt="SportEVLab" width="86" height="86"><div>'
             '<span class="tag">📰 Diario · %s</span><h1>Pronósticos deportivos de hoy</h1>'
             '<p class="lead">%s. Hemos analizado <b>%d partidos</b> de las próximas 24 horas con nuestros %s. '
             'Cada probabilidad sale de resultados reales y todos los aciertos y fallos quedan publicados.</p>%s</div></section>'
             % (HOY.strftime("%d/%m/%Y"), fecha_larga(HOY).capitalize(), len(px), "26 motores propios", cta_hero("es")))
    k = ['<div class="kpi"><div class="v">%d</div><div class="k">partidos analizados hoy</div></div>' % len(px)]
    for d, n in sorted(cuenta.items(), key=lambda z: -z[1])[:5]:
        k.append('<div class="kpi"><div class="v">%s %d</div><div class="k">%s</div></div>' % (IC.get(d, ""), n, NOM.get(d, d)))
    h.append('<div class="kpis">%s</div>' % "".join(k))

    h.append('<h2>⭐ Favoritos más claros de hoy</h2>')
    if top:
        filas = ['<tr><th>Hora</th><th>Partido</th><th>Pronóstico</th><th style="text-align:right">Probabilidad</th></tr>']
        for i, x in enumerate(top[:FREE + 4]):
            cls = ' class="lock"' if i >= FREE else ""
            filas.append('<tr%s><td class="h">%s %s</td><td>%s – %s<br><small style="color:var(--mut)">%s</small></td><td><b>%s</b> <small style="color:var(--mut)">%s</small></td><td class="n">%s</td></tr>'
                         % (cls, x["ic"], hora(x["fecha"]), escape(x["a"]), escape(x["b"]), escape(x["comp"]),
                            escape(x["pick"]), cuota(x), pc(x["prob"])))
        h.append("<table>%s</table>" % "".join(filas))
    else:
        h.append('<p class="lead">Hoy no hay partidos en las próximas horas. Mañana publicamos los siguientes.</p>')

    h.append('<div class="prem"><div><b>💎 %s</b><p>Premium: todos los pronósticos del día en Telegram, resultados en directo y correo cada mañana. 5 € al mes, cancelas cuando quieras.</p></div>'
             '<div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">Ver Premium</a><a class="btn" href="cuenta.html">Crear cuenta gratis</a></div></div>'
             % ("Ver los %d pronósticos restantes de hoy" % resto if resto > 0 else "Recibe cada pronóstico al momento"))

    if res:
        h.append('<h2>✅ Resultados de ayer</h2><table><tr><th>Deporte</th><th style="text-align:right">Aciertos</th></tr>')
        for d, (a, n) in sorted(res.items(), key=lambda z: -z[1][1]):
            h.append('<tr><td>%s %s</td><td class="n">%d de %d (%s)</td></tr>' % (IC.get(d, ""), NOM.get(d, d), a, n, pc(a / float(n))))
        h.append("</table>")
    if rec:
        h.append('<h2>📊 Acierto en directo acumulado</h2><table><tr><th>Deporte</th><th style="text-align:right">Acierto</th><th style="text-align:right">Predicciones</th></tr>')
        for d, (ac, n) in sorted(rec.items(), key=lambda z: -z[1][1]):
            h.append('<tr><td>%s %s</td><td class="n">%s</td><td class="n" style="color:var(--mut)">%d</td></tr>' % (IC.get(d, ""), NOM.get(d, d), pc(ac), n))
        h.append("</table>")

    h.append('<h2>🔎 Todos los pronósticos por deporte</h2><div class="deps">')
    for d in cuenta:
        h.append('<a href="%s">%s %s<small>%d partidos hoy →</small></a>' % (
            PAG_DEP.get(d, "equipos.html?dep=" + d), IC.get(d, ""), NOM.get(d, d), cuenta[d]))
    h.append('<a href="directo.html">🔴 En directo<small>Marcadores y pronósticos →</small></a>'
             '<a href="diario/">📰 Días anteriores<small>Todo el diario →</small></a>'
             '<a href="diario/en/%s.html">🇺🇸 Read in English<small>US Eastern times and American odds →</small></a></div>' % nombre)
    h.append('<p class="aviso">Probabilidades calculadas por SportEVLab con datos reales. No son garantías ni consejos de apuesta. '
             'Si apuestas, hazlo con responsabilidad y solo si eres mayor de 18 años.</p>')
    h.append(PIE)
    os.makedirs(DIR, exist_ok=True)
    ruta = os.path.join(DIR, nombre + ".html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return ruta, len(px), len(top)


def indice():
    pags = sorted((os.path.basename(p)[:-5] for p in glob.glob(os.path.join(DIR, "20??-??-??.html"))), reverse=True)
    titulo = "Diario de pronósticos deportivos · SportEVLab"
    desc = "Cada día, una página nueva con los pronósticos deportivos del día, los resultados de ayer y el acierto real publicado."
    h = [cabeza(titulo, desc, WEB + DIR + "/", hreflang(""))]
    h.append('<section class="hero"><img src="/img/favicon-512.png" alt="SportEVLab" width="86" height="86"><div>'
             '<span class="tag">📰 Diario</span><h1>Diario de pronósticos deportivos</h1><p class="lead">%s</p>%s</div></section>' % (desc, cta_hero("es")))
    h.append('<div class="prem"><div><b>💎 Todos los pronósticos, cada día</b><p>Telegram privado y correo cada mañana por 5 € al mes.</p></div><div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">Ver Premium</a><a class="btn" href="cuenta.html">Crear cuenta gratis</a></div></div>')
    h.append('<h2>Todos los días</h2><ul class="lista">')
    for p in pags:
        d = datetime.strptime(p, "%Y-%m-%d")
        h.append('<li><a href="diario/%s.html"><b>Pronósticos del %s</b><br><small>%s</small></a></li>' % (p, d.strftime("%d/%m/%Y"), fecha_larga(d).capitalize()))
    h.append("</ul>")
    h.append(PIE)
    with open(os.path.join(DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write("".join(h))
    return pags


# ---------------------------------------------------------------------------------------------------
# Diario en ingles (cliente de EE. UU.)
# ---------------------------------------------------------------------------------------------------
DIR_EN = DIR + "/en"
URLS_EN = []   # direcciones inglesas nuevas que tambien se avisan a Bing (las rellena pagina_hoy_en)
try:
    TZ_US = ZoneInfo("America/New_York")
except Exception:
    TZ_US = timezone(timedelta(hours=-5))
NOM_EN = {"futbol": "Soccer", "tenis": "Tennis", "baloncesto": "Basketball", "hockey": "Hockey",
          "americano": "Football", "mma": "MMA", "beisbol": "Baseball", "voleibol": "Volleyball",
          "rugby": "Rugby", "esports": "Esports"}
PICKS_EN = [("nfl-picks-today", "🏈 NFL picks today"), ("nba-picks-today", "🏀 NBA picks today"),
            ("college-football-picks-today", "🏈 College football picks"), ("college-basketball-picks-today", "🏀 College basketball picks"),
            ("nhl-picks-today", "🏒 NHL picks today"), ("mlb-picks-today", "⚾ MLB picks today"),
            ("soccer-picks-today", "⚽ Soccer picks today"), ("ufc-picks", "🥋 UFC picks")]
RG_EN = ("21+ (18+ where permitted). Statistical probabilities, not guarantees or betting advice. "
         "Gambling problem? Call or text 1-800-GAMBLER.")


def hreflang(nombre):
    """Enlaces entre la version espanola y la inglesa (nombre vacio = indices)."""
    es = WEB + DIR + "/" + (nombre + ".html" if nombre else "")
    en = WEB + DIR_EN + "/" + (nombre + ".html" if nombre else "")
    return ('<link rel="alternate" hreflang="es" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">\n' % (es, en, en))


def fecha_en(d):
    return d.strftime("%A, %B ") + str(d.day) + d.strftime(", %Y")


def hora_en(s):
    f = T.fecha(s)
    return (f.astimezone(TZ_US).strftime("%I:%M %p").lstrip("0") + " ET") if f else ""


def pc_en(x):
    return ("%.0f%%" % (x * 100)) if x is not None else "—"


def americana(dec):
    """Cuota decimal -> cuota americana (+150 / -200)."""
    if not dec or dec <= 1:
        return ""
    return ("+%d" % round((dec - 1) * 100)) if dec >= 2 else ("-%d" % round(100 / (dec - 1)))


def cuota_en(x):
    """' · odds 1.85 (casa)' -> '-118 (1.85) · casa'."""
    import re
    c = (x.get("cuota_en") or "").strip(" ·")
    m = re.search(r"odds ([0-9.]+)(?: \((.*)\))?", c)
    if not m:
        return escape(c)
    dec = float(m.group(1))
    casa = m.group(2) or ""
    # para EE. UU. solo se nombran casas con licencia allí; las demás son europeas y se dice así (igual que nav.js)
    if casa and not re.match(r"(draftkings|fanduel|betmgm|caesars|betrivers|espn ?bet|fanatics|hard ?rock|betparx|bally ?bet)", casa.strip(), re.I):
        casa = "European sportsbook"
    return "%s (%.2f)%s" % (americana(dec), dec, (" · " + casa) if casa else "")  # casa ya viene escapada


def cabeza_en(titulo, desc, url, extra=""):
    return cabeza(titulo, desc, url, extra).replace('<html lang="es">', '<html lang="en">', 1)


PIE_EN = """</main>
<footer id="foot">🔞 """ + RG_EN + """</footer>
<script src="/nav.js"></script>
<script>
try{localStorage.setItem("lang","en")}catch(e){}
function setLang(l){try{localStorage.setItem("lang",l)}catch(e){} if(l!=="en"){var a=document.querySelector('link[hreflang="es"]'); if(a){location.href=a.href;return;}} if(window.navRender) navRender(l,"diario");}
if(window.navRender) navRender("en","diario");
</script>
</body>
</html>
"""


def pagina_hoy_en():
    px = T.partidos(AHORA)
    res = T.resultados(AHORA)
    rec = T.record()
    cuenta = {}
    for x in px:
        cuenta[x["dep"]] = cuenta.get(x["dep"], 0) + 1
    top, porDep = [], {}
    for x in sorted(px, key=lambda y: -y["prob"]):
        porDep[x["dep"]] = porDep.get(x["dep"], 0) + 1
        if porDep[x["dep"]] <= 3:
            top.append(x)
    resto = len(px) - min(len(top), FREE)
    nombre = HOY.strftime("%Y-%m-%d")
    dia_us = AHORA.astimezone(TZ_US)
    url = WEB + DIR_EN + "/" + nombre + ".html"
    titulo = "Sports Picks & Predictions Today %s · SportEVLab" % HOY.strftime("%m/%d/%Y")
    deps_txt = ", ".join(NOM_EN.get(d, d).lower() for d in cuenta) or "several sports"
    desc = ("Free sports predictions for %s: %d games analyzed across %s. Top picks with their win probability, "
            "American odds, yesterday's results and our real, published accuracy." % (fecha_en(HOY), len(px), deps_txt))[:300]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
          "datePublished": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"), "dateModified": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"),
          "inLanguage": "en", "mainEntityOfPage": url, "image": WEB + "img/og-image.jpg",
          "author": {"@type": "Organization", "name": "SportEVLab", "url": WEB},
          "publisher": {"@type": "Organization", "name": "SportEVLab", "logo": {"@type": "ImageObject", "url": WEB + "img/favicon-512.png"}}}
    h = [cabeza_en(titulo, desc, url, hreflang(nombre) + '<script type="application/ld+json">%s</script>\n' % json.dumps(ld, ensure_ascii=False))]
    h.append('<section class="hero"><img src="/img/favicon-512.png" alt="SportEVLab" width="86" height="86"><div>'
             '<span class="tag">📰 Daily · %s</span><h1>Sports picks and predictions today</h1>'
             '<p class="lead">%s. We analyzed <b>%d games</b> in the next 24 hours with our 26 in-house models. '
             'Every probability comes from real results, and every hit and miss stays published. Times are US Eastern (ET).</p>%s</div></section>'
             % (HOY.strftime("%m/%d/%Y"), fecha_en(dia_us), len(px), cta_hero("en")))
    k = ['<div class="kpi"><div class="v">%d</div><div class="k">games analyzed today</div></div>' % len(px)]
    for d, n in sorted(cuenta.items(), key=lambda z: -z[1])[:5]:
        k.append('<div class="kpi"><div class="v">%s %d</div><div class="k">%s</div></div>' % (IC.get(d, ""), n, NOM_EN.get(d, d)))
    h.append('<div class="kpis">%s</div>' % "".join(k))

    h.append('<h2>⭐ Today\'s clearest picks</h2>')
    if top:
        filas = ['<tr><th>Time (ET)</th><th>Game</th><th>Pick · odds</th><th style="text-align:right">Win %</th></tr>']
        for i, x in enumerate(top[:FREE + 4]):
            cls = ' class="lock"' if i >= FREE else ""
            filas.append('<tr%s><td class="h">%s %s</td><td>%s – %s<br><small style="color:var(--mut)">%s</small></td><td><b>%s</b> <small style="color:var(--mut)">%s</small></td><td class="n">%s</td></tr>'
                         % (cls, x["ic"], hora_en(x["fecha"]), escape(x["a"]), escape(x["b"]), escape(T.comp(x["comp"], "en")),
                            escape(T.pick(x["pick"], "en")), cuota_en(x), pc_en(x["prob"])))
        h.append("<table>%s</table>" % "".join(filas))
    else:
        h.append('<p class="lead">No games in the next few hours. We publish the next ones tomorrow.</p>')

    h.append('<div class="prem"><div><b>💎 %s</b><p>Premium: every prediction of the day on Telegram, live results and a morning email. '
             '€5 a month, billed in euros (your bank converts it to dollars). Cancel anytime.</p></div>'
             '<div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">See Premium</a><a class="btn" href="cuenta.html">Create a free account</a></div></div>'
             % ("Unlock the other %d predictions today" % resto if resto > 0 else "Get every pick the moment it's out"))

    if res:
        h.append('<h2>✅ Yesterday\'s results</h2><table><tr><th>Sport</th><th style="text-align:right">Hits</th></tr>')
        for d, (a, n) in sorted(res.items(), key=lambda z: -z[1][1]):
            h.append('<tr><td>%s %s</td><td class="n">%d of %d (%s)</td></tr>' % (IC.get(d, ""), NOM_EN.get(d, d), a, n, pc_en(a / float(n))))
        h.append("</table>")
    if rec:
        h.append('<h2>📊 Live accuracy to date</h2><table><tr><th>Sport</th><th style="text-align:right">Accuracy</th><th style="text-align:right">Picks</th></tr>')
        for d, (ac, n) in sorted(rec.items(), key=lambda z: -z[1][1]):
            h.append('<tr><td>%s %s</td><td class="n">%s</td><td class="n" style="color:var(--mut)">%d</td></tr>' % (IC.get(d, ""), NOM_EN.get(d, d), pc_en(ac), n))
        h.append("</table>")

    h.append('<h2>🇺🇸 Picks by league</h2><div class="deps">')
    for slug, txt in PICKS_EN:
        if os.path.exists(os.path.join("picks", slug + ".html")):
            h.append('<a href="picks/%s.html">%s<small>Updated every day →</small></a>' % (slug, txt))
    h.append('</div><h2>🔎 All predictions by sport</h2><div class="deps">')
    for d in cuenta:
        h.append('<a href="%s">%s %s<small>%d %s today →</small></a>' % (
            PAG_DEP.get(d, "equipos.html?dep=" + d), IC.get(d, ""), NOM_EN.get(d, d), cuenta[d], "game" if cuenta[d] == 1 else "games"))
    h.append('<a href="directo.html">🔴 Live<small>Scores and predictions →</small></a>'
             '<a href="%s/">📰 Previous days<small>The whole daily →</small></a>'
             '<a href="%s/%s.html">🇪🇸 Leer en español<small>Versión en español →</small></a></div>' % (DIR_EN, DIR, nombre))
    h.append('<p class="aviso">Probabilities calculated by SportEVLab from real data. They are not guarantees or betting advice. '
             'If you bet, do it legally and responsibly, and only if you are of legal age in your state (21+ in most of the US).</p>')
    h.append(PIE_EN)
    os.makedirs(DIR_EN, exist_ok=True)
    ruta = os.path.join(DIR_EN, nombre + ".html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("".join(h))
    for u in (url, WEB + DIR_EN + "/"):
        if u not in URLS_EN:
            URLS_EN.append(u)
    return ruta


def indice_en():
    pags = sorted((os.path.basename(p)[:-5] for p in glob.glob(os.path.join(DIR_EN, "20??-??-??.html"))), reverse=True)
    titulo = "Daily Sports Picks & Predictions · SportEVLab"
    desc = "A new page every day with today's sports predictions, yesterday's results and our real, published accuracy."
    h = [cabeza_en(titulo, desc, WEB + DIR_EN + "/", hreflang(""))]
    h.append('<section class="hero"><img src="/img/favicon-512.png" alt="SportEVLab" width="86" height="86"><div>'
             '<span class="tag">📰 Daily</span><h1>Daily sports picks and predictions</h1><p class="lead">%s</p>%s</div></section>' % (desc, cta_hero("en")))
    h.append('<div class="prem"><div><b>💎 Every prediction, every day</b><p>Private Telegram and a morning email for €5 a month '
             '(billed in euros; your bank converts it to dollars).</p></div><div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">See Premium</a><a class="btn" href="cuenta.html">Create a free account</a></div></div>')
    h.append('<h2>Every day</h2><ul class="lista">')
    for p in pags:
        d = datetime.strptime(p, "%Y-%m-%d")
        h.append('<li><a href="%s/%s.html"><b>Picks for %s</b><br><small>%s</small></a></li>' % (DIR_EN, p, d.strftime("%m/%d/%Y"), fecha_en(d)))
    h.append('</ul><p class="aviso"><a href="%s/" style="color:var(--blue)">🇪🇸 Diario en español</a></p>' % DIR)
    h.append(PIE_EN)
    with open(os.path.join(DIR_EN, "index.html"), "w", encoding="utf-8") as f:
        f.write("".join(h))
    return pags


# ---------------------------------------------------------------------------------------------------
# Pares en ingles de dias antiguos (se rellenan solos a partir de la pagina espanola ya publicada)
# ---------------------------------------------------------------------------------------------------
import re  # noqa: E402

ES_A_EN_DEP = {NOM[k]: NOM_EN[k] for k in NOM}
COMP_ES_EN = {"Seis Naciones": "Six Nations", "NCAA femenina": "NCAA Women"}
DEP_ES_TXT_EN = {"fútbol americano": "football", "fútbol": "soccer", "baloncesto": "basketball", "voleibol": "volleyball",
                 "béisbol": "baseball", "tenis": "tennis", "esports": "esports"}
CASAS_US = r"(draftkings|fanduel|betmgm|caesars|betrivers|espn ?bet|fanatics|hard ?rock|betparx|bally ?bet)"
SM = '<small style="color:var(--mut)">%s</small>'
FILA_ES = re.compile(r'<tr( class="lock")?><td class="h">(\S+) (\d\d):(\d\d)</td><td>(.*?) – (.*?)<br><small[^>]*>(.*?)</small></td>'
                     r'<td><b>(.*?)</b> <small[^>]*>(.*?)</small></td><td class="n">(\d+) ?%</td></tr>')
CTAS_EN = ('<div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">See Premium</a>'
           '<a class="btn" href="cuenta.html">Create a free account</a></div>')


def cta_hero(lang):
    """Botones de Premium y cuenta gratis dentro de la cabecera, para que se vean en la primera pantalla del movil."""
    if lang == "en":
        return ('<div class="hcta" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px">'
                '<a class="btn g" href="premium.html">💎 See Premium · €5/mo</a><a class="btn" href="cuenta.html">Free account</a></div>')
    return ('<div class="hcta" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px">'
            '<a class="btn g" href="premium.html">💎 Ver Premium · 5 €/mes</a><a class="btn" href="cuenta.html">Cuenta gratis</a></div>')


def _cta_arriba(s, lang):
    """Pone los botones de la cabecera en una pagina antigua del diario si aun no los tiene."""
    if 'class="hcta"' in s or '</p></div></section>' not in s:
        return s
    return s.replace('</p></div></section>', '</p>' + cta_hero(lang) + '</div></section>', 1)


def casa_us(casa):
    """Solo se nombran casas con licencia en EE. UU.; el resto se dice 'European sportsbook'."""
    casa = (casa or "").strip()
    if casa and not re.match(CASAS_US, casa, re.I):
        return "European sportsbook"
    return casa


def hora_et_desde_madrid(hh, mm):
    t = (int(hh) * 60 + int(mm) - 6 * 60) % (24 * 60)   # Madrid (CET) -> ET: seis horas menos
    h, m = divmod(t, 60)
    return "%d:%02d %s ET" % (h % 12 or 12, m, "AM" if h < 12 else "PM")


def cuota_es_a_en(txt):
    m = re.match(r"cuota ([0-9]+(?:,[0-9]+)?) \((.*)\)$", txt.strip())
    if not m:
        return ""
    dec = float(m.group(1).replace(",", "."))
    return "%s (%.2f) · %s" % (americana(dec), dec, casa_us(m.group(2)))


def par_en_desde_es(nombre):
    """Crea diario/en/<nombre>.html traduciendo la pagina espanola ya publicada (mismos datos, horas ET,
    cuota americana primero). No inventa nada: solo reordena y traduce lo que la pagina espanola ya dice."""
    es = open(os.path.join(DIR, nombre + ".html"), encoding="utf-8").read()
    d = datetime.strptime(nombre, "%Y-%m-%d")
    n_tot = int(re.search(r'<div class="v">(\d+)</div><div class="k">partidos analizados hoy', es).group(1))
    motores = (re.search(r"con nuestros (\d+) motores", es) or [0, 26])[1]
    ld = re.search(r'"datePublished": "([^"]+)", "dateModified": "([^"]+)"', es)
    pub, mod = (ld.group(1), ld.group(2)) if ld else (nombre + "T12:00:00Z",) * 2
    kp = re.findall(r'<div class="kpi"><div class="v">(.*?)</div><div class="k">(.*?)</div></div>', es)[1:]
    mdesc = re.search(r'analizados de (.*?)\. Favoritos', es)
    if mdesc:
        deps_txt = ", ".join(DEP_ES_TXT_EN.get(x.strip().lower(), x.strip().lower()) for x in mdesc.group(1).split(","))
    else:
        deps_txt = "several sports"
    url = WEB + DIR_EN + "/" + nombre + ".html"
    titulo = "Sports Picks & Predictions Today %s · SportEVLab" % d.strftime("%m/%d/%Y")
    desc = ("Free sports predictions for %s: %d games analyzed across %s. Top picks with their win probability, "
            "American odds, yesterday's results and our real, published accuracy." % (fecha_en(d), n_tot, deps_txt))[:300]
    jl = {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
          "datePublished": pub, "dateModified": mod, "inLanguage": "en", "mainEntityOfPage": url,
          "image": WEB + "img/og-image.jpg", "author": {"@type": "Organization", "name": "SportEVLab", "url": WEB},
          "publisher": {"@type": "Organization", "name": "SportEVLab",
                        "logo": {"@type": "ImageObject", "url": WEB + "img/favicon-512.png"}}}
    h = [cabeza_en(titulo, desc, url, hreflang(nombre) + '<script type="application/ld+json">%s</script>\n' % json.dumps(jl, ensure_ascii=False))]
    h.append('<section class="hero"><img src="/img/favicon-512.png" alt="SportEVLab" width="86" height="86"><div>'
             '<span class="tag">📰 Daily · %s</span><h1>Sports picks and predictions today</h1>'
             '<p class="lead">%s. We analyzed <b>%d games</b> in the next 24 hours with our %s in-house models. '
             'Every probability comes from real results, and every hit and miss stays published. Times are US Eastern (ET).</p>%s</div></section>'
             % (d.strftime("%m/%d/%Y"), fecha_en(d), n_tot, motores, cta_hero("en")))
    k = ['<div class="kpi"><div class="v">%d</div><div class="k">games analyzed today</div></div>' % n_tot]
    for v, nom in kp:
        k.append('<div class="kpi"><div class="v">%s</div><div class="k">%s</div></div>' % (v, ES_A_EN_DEP.get(nom, nom)))
    h.append('<div class="kpis">%s</div>' % "".join(k))

    h.append('<h2>⭐ Today\'s clearest picks</h2>')
    filas = FILA_ES.findall(es)
    if filas:
        out = ['<tr><th>Time (ET)</th><th>Game</th><th>Pick · odds</th><th style="text-align:right">Win %</th></tr>']
        for lock, ic, hh, mm, a, b, comp, pick, cuota, prob in filas:
            out.append('<tr%s><td class="h">%s %s</td><td>%s – %s<br>%s</td><td><b>%s</b> %s</td><td class="n">%s%%</td></tr>'
                       % (lock or "", ic, hora_et_desde_madrid(hh, mm), a, b, SM % COMP_ES_EN.get(comp, comp),
                          "Draw" if pick == "Empate" else pick, SM % escape(cuota_es_a_en(cuota)), prob))
        h.append("<table>%s</table>" % "".join(out))
    else:
        h.append('<p class="lead">No games in the next few hours. We publish the next ones tomorrow.</p>')
    resto = re.search(r"Ver los (\d+) pronósticos restantes", es)
    h.append('<div class="prem"><div><b>💎 %s</b><p>Premium: every prediction of the day on Telegram, live results and a morning email. '
             '€5 a month, billed in euros (your bank converts it to dollars). Cancel anytime.</p></div>%s</div>'
             % ("Unlock the other %s predictions today" % resto.group(1) if resto else "Get every pick the moment it's out", CTAS_EN))

    m = re.search(r'<h2>✅ Resultados de ayer</h2><table>.*?</table>', es)
    if m:
        h.append('<h2>✅ Yesterday\'s results</h2><table><tr><th>Sport</th><th style="text-align:right">Hits</th></tr>')
        for ic, dep, a, t, p in re.findall(r'<tr><td>(\S+) (.*?)</td><td class="n">(\d+) de (\d+) \((\d+) ?%\)</td></tr>', m.group(0)):
            h.append('<tr><td>%s %s</td><td class="n">%s of %s (%s%%)</td></tr>' % (ic, ES_A_EN_DEP.get(dep, dep), a, t, p))
        h.append("</table>")
    m = re.search(r'<h2>📊 Acierto en directo acumulado</h2><table>.*?</table>', es)
    if m:
        h.append('<h2>📊 Live accuracy to date</h2><table><tr><th>Sport</th><th style="text-align:right">Accuracy</th><th style="text-align:right">Picks</th></tr>')
        for ic, dep, p, t in re.findall(r'<tr><td>(\S+) (.*?)</td><td class="n">(\d+) ?%</td><td class="n"[^>]*>(\d+)</td></tr>', m.group(0)):
            h.append('<tr><td>%s %s</td><td class="n">%s%%</td><td class="n" style="color:var(--mut)">%s</td></tr>' % (ic, ES_A_EN_DEP.get(dep, dep), p, t))
        h.append("</table>")

    h.append('<h2>🇺🇸 Picks by league</h2><div class="deps">')
    for slug, txt in PICKS_EN:
        if os.path.exists(os.path.join("picks", slug + ".html")):
            h.append('<a href="picks/%s.html">%s<small>Updated every day →</small></a>' % (slug, txt))
    h.append('</div><h2>🔎 All predictions by sport</h2><div class="deps">')
    for href, ic, dep, num in re.findall(r'<a href="((?:futbol|tenis)\.html|equipos\.html\?dep=\w+)">(\S+) (.*?)<small>(\d+) partidos hoy', es):
        h.append('<a href="%s">%s %s<small>%s %s today →</small></a>' % (href, ic, ES_A_EN_DEP.get(dep, dep), num, "game" if num == "1" else "games"))
    h.append('<a href="directo.html">🔴 Live<small>Scores and predictions →</small></a>'
             '<a href="%s/">📰 Previous days<small>The whole daily →</small></a>'
             '<a href="%s/%s.html">🇪🇸 Leer en español<small>Versión en español →</small></a></div>' % (DIR_EN, DIR, nombre))
    h.append('<p class="aviso">Probabilities calculated by SportEVLab from real data. They are not guarantees or betting advice. '
             'If you bet, do it legally and responsibly, and only if you are of legal age in your state (21+ in most of the US).</p>')
    h.append(PIE_EN)
    os.makedirs(DIR_EN, exist_ok=True)
    ruta = os.path.join(DIR_EN, nombre + ".html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return ruta


def _boton_cuenta(s, premium, cuenta):
    if 'href="cuenta.html">%s' % cuenta in s:
        return s
    a = '<a class="btn g" href="premium.html">%s</a></div>' % premium
    return s.replace(a, '<div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn g" href="premium.html">%s</a>'
                        '<a class="btn" href="cuenta.html">%s</a></div></div>' % (premium, cuenta))


def enlazar_es(nombre):
    """Anade a una pagina espanola antigua el hreflang, el enlace 'Read in English' y el boton de cuenta gratis."""
    ruta = os.path.join(DIR, nombre + ".html")
    s = o = open(ruta, encoding="utf-8").read()
    if 'hreflang="en"' not in s:
        s = s.replace('<meta name="twitter:card" content="summary_large_image">\n',
                      '<meta name="twitter:card" content="summary_large_image">\n' + hreflang(nombre), 1)
    if "diario/en/%s.html" % nombre not in s:
        s = s.replace('</div><p class="aviso">',
                      '<a href="diario/en/%s.html">🇺🇸 Read in English<small>US Eastern times and American odds →</small></a></div><p class="aviso">' % nombre, 1)
    s = s.replace('lang=l; if(window.navRender)',
                  'lang=l; if(l==="en"){var a=document.querySelector(\'link[hreflang="en"]\'); if(a){location.href=a.href;return;}} if(window.navRender)', 1)
    s = _boton_cuenta(s, "Ver Premium", "Crear cuenta gratis")
    s = _cta_arriba(s, "es")
    s = re.sub(r"<style>.*?</style>", lambda m: "<style>%s</style>" % CSS, s, count=1, flags=re.S)   # CSS actual: sin desborde en movil
    if s != o:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(s)
        return True
    return False


def limpiar_en(nombre):
    """En las paginas inglesas antiguas solo se nombran casas con licencia en EE. UU. y se anade el boton de cuenta gratis."""
    ruta = os.path.join(DIR_EN, nombre + ".html")
    s = o = open(ruta, encoding="utf-8").read()
    s = re.sub(r'(<small style="color:var\(--mut\)">[-+]\d+ \([0-9.]+\) · )([^<]*)(</small>)',
               lambda m: m.group(1) + casa_us(m.group(2).replace("&amp;", "&")) + m.group(3), s)
    s = _boton_cuenta(s, "See Premium", "Create a free account")
    s = _cta_arriba(s, "en")
    if s != o:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(s)
        return True
    return False


def completar_pares_en():
    """Garantiza que cada dia espanol tenga su pareja inglesa, enlazada y con el aviso correcto. Devuelve lo hecho."""
    hechos = {"creadas": [], "enlazadas": [], "limpias": []}
    for p in sorted(glob.glob(os.path.join(DIR, "20??-??-??.html"))):
        nombre = os.path.basename(p)[:-5]
        try:
            if not os.path.exists(os.path.join(DIR_EN, nombre + ".html")):
                par_en_desde_es(nombre)
                hechos["creadas"].append(nombre)
                u = WEB + DIR_EN + "/" + nombre + ".html"
                if u not in URLS_EN:
                    URLS_EN.append(u)
            if enlazar_es(nombre):
                hechos["enlazadas"].append(nombre)
            if os.path.exists(os.path.join(DIR_EN, nombre + ".html")) and limpiar_en(nombre):
                hechos["limpias"].append(nombre)
        except Exception as ex:   # un dia raro nunca debe romper el resto
            print("Pareja inglesa de %s no completada: %s" % (nombre, ex))
    return hechos


def sitemap(pags):
    """Mantiene las entradas fijas del mapa y anade las paginas del diario con su fecha."""
    fijas = []
    try:
        for linea in open("sitemap.xml", encoding="utf-8"):
            if "<url>" in linea and "/diario/" not in linea:
                fijas.append(linea.rstrip("\n"))
    except Exception:
        pass
    hoy = HOY.strftime("%Y-%m-%d")
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    out += fijas
    out.append('  <url><loc>%sdiario/</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>' % (WEB, hoy))
    for p in pags[:400]:
        out.append('  <url><loc>%sdiario/%s.html</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                   % (WEB, p, p, "daily" if p == hoy else "monthly", "0.8" if p == hoy else "0.5"))
    pags_en = sorted((os.path.basename(p)[:-5] for p in glob.glob(os.path.join(DIR_EN, "20??-??-??.html"))), reverse=True)
    if pags_en:
        out.append('  <url><loc>%s%s/</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>' % (WEB, DIR_EN, hoy))
    for p in pags_en[:400]:
        out.append('  <url><loc>%s%s/%s.html</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                   % (WEB, DIR_EN, p, p, "daily" if p == hoy else "monthly", "0.8" if p == hoy else "0.5"))
    out.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return len(out) - 3


def indexnow(urls):
    """Avisa a Bing (y a los buscadores de IndexNow) de las paginas nuevas. Gratis y sin cuenta."""
    urls = list(urls) + [u for u in URLS_EN if u not in urls]
    with open(CLAVE_INDEXNOW + ".txt", "w") as f:
        f.write(CLAVE_INDEXNOW)
    cuerpo = json.dumps({"host": "sportevlab.com", "key": CLAVE_INDEXNOW,
                         "keyLocation": WEB + CLAVE_INDEXNOW + ".txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=cuerpo,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as ex:
        return ex.code
    except Exception as ex:
        print("IndexNow: %s" % ex)
        return None


def main():
    try:
        inf = json.load(open(INFORME, encoding="utf-8"))
    except Exception:
        inf = {"historial": []}
    ruta, n, top = pagina_hoy()
    pags = indice()
    try:
        ruta_en = pagina_hoy_en()
        print("Página del día en inglés: %s" % ruta_en)
        print("Pares EN de días anteriores: %s" % completar_pares_en())
        indice_en()
    except Exception as ex:  # la version inglesa nunca debe romper la espanola
        print("Diario en inglés no generado hoy: %s" % ex)
    total = sitemap(pags)
    hoy = HOY.strftime("%Y-%m-%d")
    urls = [WEB + "diario/" + hoy + ".html", WEB + "diario/", WEB, WEB + "premium.html", WEB + "directo.html",
            WEB + "futbol.html", WEB + "tenis.html", WEB + "estadisticas.html"]
    # paginas de busqueda en ingles y espanol (sus pronosticos cambian cada dia)
    for carpeta in ("picks", "pronosticos"):
        urls += [WEB + carpeta + "/" + (os.path.basename(f) if not f.endswith("index.html") else "")
                 for f in sorted(glob.glob(os.path.join(carpeta, "*.html")))]
    # el aviso a los buscadores solo funciona cuando la clave ya esta publicada en la web
    estado = indexnow(urls) if os.environ.get("INDEXNOW", "1") == "1" else None
    hechos = ["Página nueva del día: %s (%d partidos, %d favoritos)" % (ruta, n, top),
              "Diario con %d páginas en total" % len(pags),
              "Mapa del sitio rehecho con %d páginas" % total,
              ("Bing y buscadores avisados de %d páginas (respuesta %s)" % (len(urls), estado)) if estado in (200, 202)
              else "Aviso a Bing pendiente (respuesta %s): se repite mañana" % estado]
    for x in hechos:
        print(x)
    hist = [h for h in inf.get("historial", []) if h.get("dia") != hoy]
    hist.append({"dia": hoy, "paginas": len(pags), "partidos": n, "indexnow": estado})
    inf = {"fecha": AHORA.strftime("%Y-%m-%d %H:%M UTC"), "hechos": hechos, "paginas_diario": len(pags),
           "paginas_sitemap": total, "historial": hist[-90:]}
    with open(INFORME, "w", encoding="utf-8") as f:
        json.dump(inf, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
