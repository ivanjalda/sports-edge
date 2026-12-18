# -*- coding: utf-8 -*-
"""SportEVLab - pagina de temporada «College Football Playoff 2026-27 picks» (EN, publico de EE. UU.) y
«Pronosticos College Football Playoff» (ES). Mismo metodo que scripts/pagina_nfl_playoffs.py.
Cuadro y calendario comprobados el 18/12/2026 en collegefootballplayoff.com (calendario oficial de TV), ESPN y
NCAA.com (coinciden en cruces, fechas, horas ET, canales y sedes). Primera ronda 18-19/12/2026 en campus, cuartos
30/12/2026 y 01/01/2027, semifinales 14 y 15/01/2027, final nacional lunes 25/01/2027, 7:30 PM ET, Allegiant
Stadium (Las Vegas), ABC/ESPN. Los cruces de cuartos y semis dependen de los resultados: se muestran como «ganador de».
Los pronosticos se cargan solos en el navegador desde data/equipos_ncaaf.json (picks/landing.js), igual que
la pagina «College Football picks today». Sin precios nuevos: Premium sigue llevando a premium.html.
Uso: python3 scripts/pagina_cfp.py  (escribe solo estas dos paginas)."""
import json
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paginas_busqueda import CSS, TXT, WEB, RAIZ  # noqa: E402

SLUG = {"en": "picks/college-football-playoff-picks", "es": "pronosticos/pronosticos-college-football-playoff"}
FIN_ISO = "2027-01-26T00:30:00Z"  # 7:30 PM ET del lunes 25/01/2027 (UTC-5)

# ronda/partido EN, ronda/partido ES, fecha EN, fecha ES, hora ET, canal, hora Madrid
FR_EN, FR_ES = "First Round", "Primera ronda"
CUARTOS_EN, CUARTOS_ES = "Quarterfinal", "Cuartos de final"
CALENDARIO = [
    (FR_EN + " · No. 9 Indiana at No. 8 BYU · LaVell Edwards Stadium, Provo, UT", FR_ES + " · n.º 9 Indiana en n.º 8 BYU · LaVell Edwards Stadium, Provo (Utah)",
     "Fri, Dec 18", "vie 18 dic", "8:00 PM", "ESPN", "02:00 (ya sáb 19/12)"),
    (FR_EN + " · No. 11 Iowa at No. 6 Tennessee · Neyland Stadium, Knoxville, TN", FR_ES + " · n.º 11 Iowa en n.º 6 Tennessee · Neyland Stadium, Knoxville (Tennessee)",
     "Sat, Dec 19", "sáb 19 dic", "12:00 PM", "ABC/ESPN", "18:00"),
    (FR_EN + " · No. 12 Boise State at No. 5 Texas · DKR-Texas Memorial Stadium, Austin, TX", FR_ES + " · n.º 12 Boise State en n.º 5 Texas · DKR-Texas Memorial Stadium, Austin (Texas)",
     "Sat, Dec 19", "sáb 19 dic", "3:30 PM", "TNT/truTV/HBO Max", "21:30"),
    (FR_EN + " · No. 10 Texas Tech at No. 7 Miami · Hard Rock Stadium, Miami Gardens, FL", FR_ES + " · n.º 10 Texas Tech en n.º 7 Miami · Hard Rock Stadium, Miami Gardens (Florida)",
     "Sat, Dec 19", "sáb 19 dic", "7:30 PM", "TNT/truTV/HBO Max", "01:30 (ya dom 20/12)"),
    (CUARTOS_EN + " · Fiesta Bowl · No. 2 Utah vs. Texas Tech/Miami winner · State Farm Stadium, Glendale, AZ",
     CUARTOS_ES + " · Fiesta Bowl · n.º 2 Utah vs. ganador Texas Tech/Miami · State Farm Stadium, Glendale (Arizona)",
     "Wed, Dec 30", "mié 30 dic", "7:30 PM", "TNT/truTV/HBO Max", "01:30 (ya jue 31/12)"),
    (CUARTOS_EN + " · Cotton Bowl · No. 3 Notre Dame vs. Iowa/Tennessee winner · AT&T Stadium, Arlington, TX",
     CUARTOS_ES + " · Cotton Bowl · n.º 3 Notre Dame vs. ganador Iowa/Tennessee · AT&T Stadium, Arlington (Texas)",
     "Fri, Jan 1", "vie 1 ene", "12:00 PM", "TNT/truTV/HBO Max", "18:00"),
    (CUARTOS_EN + " · Peach Bowl · No. 1 Georgia vs. Indiana/BYU winner · Mercedes-Benz Stadium, Atlanta, GA",
     CUARTOS_ES + " · Peach Bowl · n.º 1 Georgia vs. ganador Indiana/BYU · Mercedes-Benz Stadium, Atlanta (Georgia)",
     "Fri, Jan 1", "vie 1 ene", "4:00 PM", "ABC/ESPN", "22:00"),
    (CUARTOS_EN + " · Rose Bowl · No. 4 Wake Forest vs. Texas/Boise State winner · Rose Bowl, Pasadena, CA",
     CUARTOS_ES + " · Rose Bowl · n.º 4 Wake Forest vs. ganador Texas/Boise State · Rose Bowl, Pasadena (California)",
     "Fri, Jan 1", "vie 1 ene", "8:00 PM", "ESPN", "02:00 (ya sáb 2/01)"),
    ("Semifinal · Orange Bowl · Rose Bowl winner vs. Peach Bowl winner · Hard Rock Stadium, Miami Gardens, FL",
     "Semifinal · Orange Bowl · ganador Rose Bowl vs. ganador Peach Bowl · Hard Rock Stadium, Miami Gardens (Florida)",
     "Thu, Jan 14", "jue 14 ene", "7:30 PM", "TNT/truTV/HBO Max", "01:30 (ya vie 15/01)"),
    ("Semifinal · Sugar Bowl · Cotton Bowl winner vs. Fiesta Bowl winner · Caesars Superdome, New Orleans, LA",
     "Semifinal · Sugar Bowl · ganador Cotton Bowl vs. ganador Fiesta Bowl · Caesars Superdome, Nueva Orleans (Luisiana)",
     "Fri, Jan 15", "vie 15 ene", "7:30 PM", "ABC/ESPN", "01:30 (ya sáb 16/01)"),
    ("National Championship · Orange Bowl winner vs. Sugar Bowl winner · Allegiant Stadium, Las Vegas, NV",
     "Final nacional · ganador Orange Bowl vs. ganador Sugar Bowl · Allegiant Stadium, Las Vegas (Nevada)",
     "Mon, Jan 25", "lun 25 ene", "7:30 PM", "ABC/ESPN", "01:30 (ya mar 26/01)"),
]

T = {
    "en": {
        "title": "College Football Playoff 2026-27 Picks: Bracket, Schedule & Free Predictions | SportEVLab",
        "desc": "College Football Playoff 2026-27 bracket and schedule (first round Dec 18-19, quarterfinals Dec 30 and Jan 1, "
                "national championship Jan 25 in Las Vegas) with free picks from our data model and our public record. No guarantees.",
        "tag": "🏈 College Football Playoff 2026-27",
        "h1": "College Football Playoff 2026-27 picks",
        "lead": "The full 12-team bracket: first round on campus Dec 18-19, quarterfinals Dec 30 and Jan 1, semifinals Jan 14-15 "
                "and the national championship on Monday, January 25, 2027 in Las Vegas. Free picks show the win probability our "
                "model gives each team and the best odds we find. Picks are saved before kickoff and never edited.",
        "cuenta": "days until the national championship", "hoy": "The national championship is today", "fin": "The national championship has been played. Our next picks are on the College Football page.",
        "picks_h": "🏈 Next college football games: our picks", "carga": "Loading the next college football picks…",
        "cal_h": "College Football Playoff 2026-27 bracket and schedule", "cal_th": ("Game", "Date", "Kickoff (ET)", "TV"),
        "cal_n": "Seeds, matchups, dates, kickoff times, TV and venues as published by the CFP (checked Dec 18, 2026). Quarterfinal "
                 "and semifinal opponents depend on the results; times can still change.",
        "how_h": "How we pick playoff games",
        "how": ["A rating model built only from real results, with home field (first-round games are on campus; bowls are neutral sites).",
                "Few games and big upsets: one result changes a record a lot. We show every hit and miss, so you can judge.",
                "We compare our probability with the betting market and show the best odds we find, American odds first.",
                "No profits promised. A probability is not a sure thing, and each playoff game is a single game."],
        "faq": [("When is the College Football Playoff national championship?", "Monday, January 25, 2027, at 7:30 PM ET, at "
                 "Allegiant Stadium in Las Vegas. It airs on ABC and ESPN."),
                ("When does the 2026-27 College Football Playoff start?", "The first round is on campus: Friday December 18 "
                 "(Indiana at BYU, 8:00 PM ET) and Saturday December 19 (three games). Quarterfinals are December 30 and "
                 "January 1, semifinals January 14-15."),
                ("Are your college football picks free?", "Yes. The clearest picks are free on this page and, with a free account, "
                 "you see all of them on the web. Premium (€5 a month) sends every pick to your private Telegram and inbox."),
                ("Do you take bets?", "No. SportEVLab is not a sportsbook; we only publish probabilities. If you bet, do it "
                 "legally, responsibly and only if you are 21+ (where permitted).")],
        "faq_h": "Frequently asked questions",
        "prem_h": "💎 Every playoff pick in your Telegram",
        "prem": "Premium: every pick across 12 sports, your personal Telegram with the picks for your sports, live results and a "
                "daily email. Cancel any time.",
        "premb": "See Premium", "freeb": "Create a free account", "nflb": "College Football picks today (all games)",
        "mas_h": "More free picks", "otra": "🌐 En español",
        "fuente": "Sources: College Football Playoff (collegefootballplayoff.com, 2026-27 schedule), ESPN and NCAA.com, checked on December 18, 2026.",
        "rg": TXT["en"]["rg"], "otras": TXT["en"]["otras"],
    },
    "es": {
        "title": "Pronósticos College Football Playoff 2026-27: cuadro, calendario y probabilidades | SportEVLab",
        "desc": "Cuadro y calendario del College Football Playoff 2026-27 (primera ronda 18-19 de diciembre, cuartos 30/12 y 1/01, "
                "final nacional el 25 de enero en Las Vegas), con hora de España, pronósticos gratis y nuestro historial público.",
        "tag": "🏈 College Football Playoff 2026-27",
        "h1": "Pronósticos del College Football Playoff 2026-27",
        "lead": "El cuadro completo de 12 equipos: primera ronda en campus el 18 y 19 de diciembre, cuartos el 30 de diciembre y "
                "el 1 de enero, semifinales el 14 y 15 de enero y la final nacional el lunes 25 de enero de 2027 en Las Vegas. "
                "Los pronósticos gratis muestran la probabilidad que nuestro modelo da a cada equipo y la mejor cuota encontrada. "
                "Cada pronóstico se guarda antes del partido y no se cambia.",
        "cuenta": "días para la final nacional", "hoy": "La final nacional es hoy", "fin": "La final nacional ya se jugó. Los siguientes pronósticos están en la página de fútbol americano universitario.",
        "picks_h": "🏈 Próximos partidos de fútbol americano universitario: nuestros pronósticos", "carga": "Cargando los próximos pronósticos…",
        "cal_h": "Cuadro y calendario del College Football Playoff 2026-27", "cal_th": ("Partido", "Fecha", "Hora ET (EE. UU.)", "TV (EE. UU.)", "Hora de España"),
        "cal_n": "Cabezas de serie, cruces, fechas, horas, canales y estadios según el CFP (comprobado el 18/12/2026). Los rivales de "
                 "cuartos y semifinales dependen de los resultados; las horas aún pueden cambiar. Hora de España peninsular "
                 "(ET + 6 h): las de madrugada son ya del día siguiente.",
        "how_h": "Cómo pronosticamos los playoffs",
        "how": ["Un modelo de valoración hecho solo con resultados reales, con ventaja de campo (la primera ronda es en campus; los bowls, en campo neutral).",
                "Hay pocos partidos y sorpresas grandes: un resultado cambia mucho el acierto. Enseñamos cada acierto y cada fallo.",
                "Comparamos nuestra probabilidad con el mercado de apuestas y mostramos la mejor cuota (decimal y americana).",
                "No prometemos ganancias. Una probabilidad no es una certeza y cada partido de playoff es un único partido."],
        "faq": [("¿Cuándo es la final nacional del College Football Playoff?", "El lunes 25 de enero de 2027 a las 7:30 PM hora del "
                 "Este (01:30 del martes 26 en España peninsular), en el Allegiant Stadium de Las Vegas. La emiten ABC y ESPN en EE. UU."),
                ("¿Cuándo empieza el College Football Playoff 2026-27?", "La primera ronda se juega en los campus: viernes 18 de "
                 "diciembre (Indiana en BYU, 8:00 PM ET) y sábado 19 (tres partidos). Los cuartos son el 30 de diciembre y el 1 de "
                 "enero, y las semifinales el 14 y 15 de enero."),
                ("¿Son gratis los pronósticos?", "Sí. Los más claros se ven gratis en esta página y, con una cuenta "
                 "gratis, todos en la web. Premium (5 € al mes) te manda cada pronóstico a tu Telegram privado y a tu correo."),
                ("¿Aceptáis apuestas?", "No. SportEVLab no es una casa de apuestas: solo publicamos probabilidades. Si apuestas, "
                 "hazlo de forma legal y responsable y solo si tienes la edad (18+ en España, 21+ en la mayoría de EE. UU.).")],
        "faq_h": "Preguntas frecuentes",
        "prem_h": "💎 Todos los pronósticos de playoffs en tu Telegram",
        "prem": TXT["es"]["prem"],
        "premb": "Ver Premium", "freeb": "Crear cuenta gratis", "nflb": "Pronósticos de fútbol americano universitario hoy",
        "mas_h": "Más pronósticos gratis", "otra": "🌐 In English",
        "fuente": "Fuentes: College Football Playoff (collegefootballplayoff.com, calendario 2026-27), ESPN y NCAA.com, comprobado el 18 de diciembre de 2026.",
        "rg": TXT["es"]["rg"], "otras": TXT["es"]["otras"],
    },
}


# SportsEvent por partido: nombre, inicio ISO (ET = UTC-5), estadio, ciudad, estado
EVENTOS = [
    ("CFP First Round: Indiana at BYU", "2026-12-18T20:00:00-05:00", "LaVell Edwards Stadium", "Provo", "UT"),
    ("CFP First Round: Iowa at Tennessee", "2026-12-19T12:00:00-05:00", "Neyland Stadium", "Knoxville", "TN"),
    ("CFP First Round: Boise State at Texas", "2026-12-19T15:30:00-05:00", "DKR-Texas Memorial Stadium", "Austin", "TX"),
    ("CFP First Round: Texas Tech at Miami", "2026-12-19T19:30:00-05:00", "Hard Rock Stadium", "Miami Gardens", "FL"),
    ("Fiesta Bowl (CFP Quarterfinal)", "2026-12-30T19:30:00-05:00", "State Farm Stadium", "Glendale", "AZ"),
    ("Cotton Bowl (CFP Quarterfinal)", "2027-01-01T12:00:00-05:00", "AT&T Stadium", "Arlington", "TX"),
    ("Peach Bowl (CFP Quarterfinal)", "2027-01-01T16:00:00-05:00", "Mercedes-Benz Stadium", "Atlanta", "GA"),
    ("Rose Bowl (CFP Quarterfinal)", "2027-01-01T20:00:00-05:00", "Rose Bowl", "Pasadena", "CA"),
    ("Orange Bowl (CFP Semifinal)", "2027-01-14T19:30:00-05:00", "Hard Rock Stadium", "Miami Gardens", "FL"),
    ("Sugar Bowl (CFP Semifinal)", "2027-01-15T19:30:00-05:00", "Caesars Superdome", "New Orleans", "LA"),
]
SUB = [{"@context": "https://schema.org", "@type": "SportsEvent", "name": n, "sport": "American football", "startDate": d,
        "eventStatus": "https://schema.org/EventScheduled",
        "location": {"@type": "StadiumOrArena", "name": e,
                     "address": {"@type": "PostalAddress", "addressLocality": c, "addressRegion": r, "addressCountry": "US"}},
        "organizer": {"@type": "SportsOrganization", "name": "College Football Playoff"}} for n, d, e, c, r in EVENTOS]

EXTRA_CSS = """.sb-k{display:flex;gap:14px;align-items:center;flex-wrap:wrap;background:var(--card);border:1px solid rgba(233,185,73,.45);border-radius:14px;padding:14px 18px;margin:16px 0}
.sb-k b{font-size:30px;color:var(--gold)}.sb-k span{color:var(--mut)}
.lp-t td:first-child{font-weight:700}.lp-n{color:var(--mut);font-size:13px;margin:8px 0 0}"""


def url(lang):
    return WEB + SLUG[lang] + ".html"


def pagina(lang):
    X = T[lang]
    olang = "es" if lang == "en" else "en"
    if lang == "en":
        cab = "<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % X["cal_th"]
        filas = "".join("<tr><td>%s</td><td class=\"lp-h\">%s</td><td>%s ET</td><td>%s</td></tr>" % (escape(r[0]), r[2], r[4], escape(r[5])) for r in CALENDARIO)
    else:
        cab = "<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % X["cal_th"]
        filas = "".join("<tr><td>%s</td><td class=\"lp-h\">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (escape(r[1]), r[3], r[4], escape(r[5]), r[6])
                        for r in CALENDARIO)
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in X["faq"]]},
          {"@context": "https://schema.org", "@type": "SportsEvent", "name": "College Football Playoff National Championship 2027", "sport": "American football",
           "startDate": "2027-01-25T19:30:00-05:00", "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "StadiumOrArena", "name": "Allegiant Stadium",
                        "address": {"@type": "PostalAddress", "addressLocality": "Las Vegas", "addressRegion": "NV", "addressCountry": "US"}},
           "organizer": {"@type": "SportsOrganization", "name": "College Football Playoff"}},
          ] + SUB + [
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "SportEVLab", "item": WEB},
              {"@type": "ListItem", "position": 2, "name": X["otras"], "item": WEB + SLUG[lang].split("/")[0] + "/"},
              {"@type": "ListItem", "position": 3, "name": X["h1"], "item": url(lang)}]}]
    nfl = "picks/college-football-picks-today.html" if lang == "en" else "pronosticos/pronosticos-futbol-americano-universitario-ncaa.html"
    diario = "diario/en/" if lang == "en" else "diario/"
    cfg = {"lang": lang, "liga": "College Football", "archivos": ["equipos_ncaaf"], "otra": "/" + SLUG[olang] + ".html"}
    textos = {"c": X["cuenta"], "h": X["hoy"], "f": X["fin"]}
    h = """<!DOCTYPE html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>%(t)s</title>
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(u)s">
<link rel="alternate" hreflang="%(lang)s" href="%(u)s">
<link rel="alternate" hreflang="%(olang)s" href="%(ou)s">
<link rel="alternate" hreflang="x-default" href="%(uen)s">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/img/favicon-192.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta name="theme-color" content="#0b0f17">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SportEVLab">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta property="og:image" content="https://sportevlab.com/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">%(ld)s</script>
<style>%(css)s
%(xcss)s</style>
</head>
<body>
<header id="top"></header>
<main>
<section class="lp-hero"><div><span class="lp-tag">%(tag)s</span><h1>%(h1)s</h1><p class="lp-lead">%(lead)s</p></div>
<div class="lp-cta"><a class="p" href="premium.html">%(premb)s</a><a class="f" href="cuenta.html">%(freeb)s</a><a class="f" href="%(nfl)s">%(nflb)s</a></div></section>
<div class="sb-k" id="sb-k"><b id="sb-n">🏈</b><span id="sb-t">CFP National Championship · %(sbf)s · Allegiant Stadium, Las Vegas</span></div>
<div id="lp-rec"></div>
<h2>%(picks_h)s</h2>
<div id="lp-picks"><p class="lp-none">%(carga)s</p></div>%(tzs)s
<div class="lp-prem"><div><b>%(prem_h)s</b><p>%(prem)s</p></div><a href="premium.html">%(premb)s</a></div>
<h2>%(cal_h)s</h2>
<table class="lp-t">%(cab)s%(filas)s</table>
<p class="lp-n">%(cal_n)s</p>
<div id="lp-ult"></div>
<h2>%(how_h)s</h2>
<div class="lp-g">%(how)s</div>
<h2>%(faq_h)s</h2>
<div class="lp-g">%(faq)s</div>
<h2>%(mas_h)s</h2>
<div class="lp-g"><a href="%(nfl)s">🏈 %(nflb)s</a><a href="%(diario)s">📰 %(diario_t)s</a><a href="%(hub)s/">🏟️ %(otras)s</a><a href="%(ourl)s">%(otra)s</a></div>
<p class="lp-n">%(fuente)s</p>
<p class="lp-rg">🔞 %(rg)s</p>
</main>
<footer>© SportEVLab · Community16 LLC · <a href="legal.html" style="color:var(--blue)">Legal</a> · contacto@sportevlab.com</footer>
<script>window.LANDING=%(cfg)s;
(function(){var X=%(tx)s,k=new Date("%(sb)s").getTime(),n=document.getElementById("sb-n"),t=document.getElementById("sb-t");
var d=Math.floor((k-Date.now())/86400000);if(!n||!t)return;
if(d>=1){n.textContent=d;t.textContent=X.c+" · %(sbf)s · Las Vegas";}
else if(d>=0&&Date.now()<k+5*3600000){n.textContent="🏆";t.textContent=X.h;}else{n.textContent="🏈";t.textContent=X.f;}})();</script>
<script src="/nav.js"></script>
<script src="/picks/landing.js"></script>
</body>
</html>
""" % {"lang": lang, "olang": olang, "t": escape(X["title"]), "d": escape(X["desc"]), "u": url(lang), "ou": url(olang),
       "uen": url("en"), "ld": json.dumps(ld, ensure_ascii=False), "css": CSS, "xcss": EXTRA_CSS, "tag": X["tag"],
       "h1": escape(X["h1"]), "lead": escape(X["lead"]), "premb": X["premb"], "freeb": X["freeb"], "nfl": nfl,
       "nflb": escape(X["nflb"]), "sbf": "Mon, Jan 25, 2027" if lang == "en" else "lun 25/01/2027",
       "picks_h": X["picks_h"], "carga": X["carga"],
       "tzs": ('<p class="lp-tz" id="lp-tzs">Game times: Eastern Time (ET).</p>' if lang == "en" else ""),
       "prem_h": X["prem_h"], "prem": escape(X["prem"]), "cal_h": X["cal_h"], "cab": cab, "filas": filas,
       "cal_n": escape(X["cal_n"]), "how_h": X["how_h"], "how": "".join("<div><p>%s</p></div>" % escape(x) for x in X["how"]),
       "faq_h": X["faq_h"], "faq": "".join("<div><b>%s</b><p>%s</p></div>" % (escape(q), escape(a)) for q, a in X["faq"]),
       "mas_h": X["mas_h"], "diario": diario, "diario_t": "Today's daily report" if lang == "en" else "Diario de hoy",
       "hub": SLUG[lang].split("/")[0], "otras": X["otras"], "ourl": SLUG[olang] + ".html", "otra": X["otra"],
       "fuente": escape(X["fuente"]), "rg": escape(X["rg"]), "cfg": json.dumps(cfg, ensure_ascii=False),
       "tx": json.dumps(textos, ensure_ascii=False), "sb": FIN_ISO}
    ruta = os.path.join(RAIZ, SLUG[lang] + ".html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(h)
    return url(lang)


if __name__ == "__main__":
    for l in ("en", "es"):
        print(pagina(l))
