# -*- coding: utf-8 -*-
"""SportEVLab - pagina de temporada «NFL playoff & Super Bowl LXI picks» (EN, publico de EE. UU.) y
«Pronosticos playoffs NFL y Super Bowl LXI» (ES).
Calendario comprobado el 18/12/2026 (NFL, publicado por fbschedules.com; fecha, estadio y TV de la Super Bowl
confirmados tambien por NBC): Wild Card 16-18/01/2027, Divisional 23-24/01, finales de conferencia 31/01,
Super Bowl LXI domingo 14/02/2027, 6:30 PM ET, SoFi Stadium (Inglewood, California), ESPN/ABC.
Los pronosticos se cargan solos en el navegador desde data/equipos_nfl.json (picks/landing.js), igual que
la pagina «NFL picks today». Sin precios nuevos: Premium sigue llevando a premium.html.
Uso: python3 scripts/pagina_nfl_playoffs.py  (escribe solo estas dos paginas)."""
import json
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paginas_busqueda import CSS, TXT, WEB, RAIZ  # noqa: E402

SLUG = {"en": "picks/nfl-playoff-super-bowl-picks", "es": "pronosticos/pronosticos-playoffs-nfl-super-bowl"}
SB_ISO = "2027-02-14T23:30:00Z"  # 6:30 PM ET (hora del Este, UTC-5 en febrero)

# ronda, fecha EN, fecha ES, horas ET (EN), horas ET -> Madrid (ES)
CALENDARIO = [
    ("Wild Card", "Wild Card (comodines)", "Sat, Jan 16", "sáb 16 ene", "4:30 PM · 8:00 PM ET", "22:30 · 02:00"),
    ("Wild Card", "Wild Card (comodines)", "Sun, Jan 17", "dom 17 ene", "1:00 PM · 4:30 PM · 8:15 PM ET", "19:00 · 22:30 · 02:15"),
    ("Wild Card", "Wild Card (comodines)", "Mon, Jan 18", "lun 18 ene", "8:15 PM ET", "02:15"),
    ("Divisional Round", "Ronda divisional", "Sat, Jan 23", "sáb 23 ene", "4:30 PM · 8:15 PM ET", "22:30 · 02:15"),
    ("Divisional Round", "Ronda divisional", "Sun, Jan 24", "dom 24 ene", "3:00 PM · 6:30 PM ET", "21:00 · 00:30"),
    ("Conference Championships (NFC · AFC)", "Finales de conferencia (NFC · AFC)", "Sun, Jan 31", "dom 31 ene",
     "3:00 PM · 6:30 PM ET", "21:00 · 00:30"),
    ("Super Bowl LXI · SoFi Stadium, Inglewood, CA · ESPN/ABC", "Super Bowl LXI · SoFi Stadium, Inglewood (California) · ESPN/ABC",
     "Sun, Feb 14", "dom 14 feb", "6:30 PM ET", "00:30 (ya lunes 15/02)"),
]

T = {
    "en": {
        "title": "NFL Playoff & Super Bowl LXI Picks 2027: Schedule & Free Predictions | SportEVLab",
        "desc": "NFL playoff schedule 2027 (Wild Card Jan 16-18 to Super Bowl LXI on Feb 14 at SoFi Stadium) with free "
                "picks and win probabilities from our data model, plus our public record. No guarantees, no hype.",
        "tag": "🏈 NFL Playoffs · Super Bowl LXI",
        "h1": "NFL playoff & Super Bowl LXI picks",
        "lead": "Every playoff game from Wild Card weekend to Super Bowl LXI on Sunday, February 14, 2027 at SoFi Stadium, "
                "with the win probability our model gives each team and the best odds we find. Picks are saved before "
                "kickoff and never edited.",
        "cuenta": "days until Super Bowl LXI", "hoy": "Super Bowl LXI is today", "fin": "Super Bowl LXI has been played. Our next picks are on the NFL page.",
        "picks_h": "🏈 Next NFL games: our picks", "carga": "Loading the next NFL picks…",
        "cal_h": "NFL playoff schedule 2027", "cal_th": ("Round", "Date", "Kickoff (ET)"),
        "cal_n": "Matchups are set after Week 18. Kickoff times as published on the NFL schedule (checked Dec 18, 2026); "
                 "they can still change.",
        "how_h": "How we pick playoff games",
        "how": ["The same Elo-style model as the regular season, built only from real results, with home field and rest.",
                "Playoff games are few: one upset changes a record a lot. We show every hit and miss, so you can judge.",
                "We compare our probability with the betting market and show the best odds we find, American odds first.",
                "No profits promised. A probability is not a sure thing, and the Super Bowl is one single game."],
        "faq": [("When is Super Bowl LXI?", "Sunday, February 14, 2027, at 6:30 PM ET (3:30 PM PT), at SoFi Stadium in "
                 "Inglewood, California. It airs on ESPN and ABC."),
                ("When do the 2027 NFL playoffs start?", "Wild Card weekend is Saturday January 16 to Monday January 18, 2027; "
                 "the Divisional Round is January 23-24 and both Conference Championships are on Sunday January 31."),
                ("Are your NFL playoff picks free?", "Yes. The clearest picks are free on this page and, with a free account, "
                 "you see all of them on the web. Premium (€5 a month) sends every pick to your private Telegram and inbox."),
                ("Do you take bets?", "No. SportEVLab is not a sportsbook; we only publish probabilities. If you bet, do it "
                 "legally, responsibly and only if you are 21+ (where permitted).")],
        "faq_h": "Frequently asked questions",
        "prem_h": "💎 Every playoff pick in your Telegram",
        "prem": "Premium: every pick across 12 sports, your personal Telegram with the picks for your sports, live results and a "
                "daily email. Cancel any time.",
        "premb": "See Premium", "freeb": "Create a free account", "nflb": "NFL picks today (all games)",
        "mas_h": "More free picks", "otra": "🌐 En español",
        "fuente": "Sources: NFL schedule as published by fbschedules.com and NBC (Super Bowl LXI date, venue and TV), checked on December 18, 2026.",
        "rg": TXT["en"]["rg"], "otras": TXT["en"]["otras"],
    },
    "es": {
        "title": "Pronósticos playoffs NFL y Super Bowl LXI 2027: calendario y probabilidades | SportEVLab",
        "desc": "Calendario de los playoffs de la NFL 2027 (Wild Card del 16 al 18 de enero hasta la Super Bowl LXI el 14 de "
                "febrero en el SoFi Stadium), con hora de España, pronósticos gratis y nuestro historial público.",
        "tag": "🏈 Playoffs NFL · Super Bowl LXI",
        "h1": "Pronósticos de los playoffs de la NFL y la Super Bowl LXI",
        "lead": "Todos los partidos de playoffs, desde el fin de semana de Wild Card hasta la Super Bowl LXI del domingo 14 de "
                "febrero de 2027 en el SoFi Stadium, con la probabilidad que nuestro modelo da a cada equipo y la mejor cuota "
                "encontrada. Cada pronóstico se guarda antes del partido y no se cambia.",
        "cuenta": "días para la Super Bowl LXI", "hoy": "La Super Bowl LXI es hoy", "fin": "La Super Bowl LXI ya se jugó. Los siguientes pronósticos están en la página de NFL.",
        "picks_h": "🏈 Próximos partidos de NFL: nuestros pronósticos", "carga": "Cargando los próximos pronósticos de NFL…",
        "cal_h": "Calendario de los playoffs de la NFL 2027", "cal_th": ("Ronda", "Fecha", "Hora ET (EE. UU.)", "Hora de España"),
        "cal_n": "Los cruces se conocen al acabar la semana 18. Horas según el calendario de la NFL (comprobado el 18/12/2026); "
                 "aún pueden cambiar. Hora de España peninsular (ET + 6 h): las de madrugada son ya del día siguiente.",
        "how_h": "Cómo pronosticamos los playoffs",
        "how": ["El mismo modelo tipo Elo de la temporada regular, hecho solo con resultados reales, con ventaja de campo y descanso.",
                "Hay pocos partidos de playoffs: una sorpresa cambia mucho el acierto. Enseñamos cada acierto y cada fallo.",
                "Comparamos nuestra probabilidad con el mercado de apuestas y mostramos la mejor cuota (decimal y americana).",
                "No prometemos ganancias. Una probabilidad no es una certeza y la Super Bowl es un único partido."],
        "faq": [("¿Cuándo es la Super Bowl LXI?", "El domingo 14 de febrero de 2027 a las 6:30 PM hora del Este (00:30 del lunes "
                 "15 en España peninsular), en el SoFi Stadium de Inglewood (California). La emiten ESPN y ABC en EE. UU."),
                ("¿Cuándo empiezan los playoffs de la NFL 2027?", "El fin de semana de Wild Card va del sábado 16 al lunes 18 de "
                 "enero de 2027; la ronda divisional es el 23 y 24 de enero y las dos finales de conferencia, el domingo 31."),
                ("¿Son gratis los pronósticos de playoffs?", "Sí. Los más claros se ven gratis en esta página y, con una cuenta "
                 "gratis, todos en la web. Premium (5 € al mes) te manda cada pronóstico a tu Telegram privado y a tu correo."),
                ("¿Aceptáis apuestas?", "No. SportEVLab no es una casa de apuestas: solo publicamos probabilidades. Si apuestas, "
                 "hazlo de forma legal y responsable y solo si tienes la edad (18+ en España, 21+ en la mayoría de EE. UU.).")],
        "faq_h": "Preguntas frecuentes",
        "prem_h": "💎 Todos los pronósticos de playoffs en tu Telegram",
        "prem": TXT["es"]["prem"],
        "premb": "Ver Premium", "freeb": "Crear cuenta gratis", "nflb": "Pronósticos NFL hoy (todos los partidos)",
        "mas_h": "Más pronósticos gratis", "otra": "🌐 In English",
        "fuente": "Fuentes: calendario de la NFL publicado por fbschedules.com y NBC (fecha, estadio y TV de la Super Bowl LXI), comprobado el 18 de diciembre de 2026.",
        "rg": TXT["es"]["rg"], "otras": TXT["es"]["otras"],
    },
}

EXTRA_CSS = """.sb-k{display:flex;gap:14px;align-items:center;flex-wrap:wrap;background:var(--card);border:1px solid rgba(233,185,73,.45);border-radius:14px;padding:14px 18px;margin:16px 0}
.sb-k b{font-size:30px;color:var(--gold)}.sb-k span{color:var(--mut)}
.lp-t td:first-child{font-weight:700}.lp-n{color:var(--mut);font-size:13px;margin:8px 0 0}"""


def url(lang):
    return WEB + SLUG[lang] + ".html"


def pagina(lang):
    X = T[lang]
    olang = "es" if lang == "en" else "en"
    if lang == "en":
        cab = "<tr><th>%s</th><th>%s</th><th>%s</th></tr>" % X["cal_th"]
        filas = "".join("<tr><td>%s</td><td class=\"lp-h\">%s</td><td>%s</td></tr>" % (escape(r[0]), r[2], r[4]) for r in CALENDARIO)
    else:
        cab = "<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % X["cal_th"]
        filas = "".join("<tr><td>%s</td><td class=\"lp-h\">%s</td><td>%s</td><td>%s</td></tr>" % (escape(r[1]), r[3], r[4].replace(" ET", ""), r[5])
                        for r in CALENDARIO)
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in X["faq"]]},
          {"@context": "https://schema.org", "@type": "SportsEvent", "name": "Super Bowl LXI", "sport": "American football",
           "startDate": "2027-02-14T18:30:00-05:00", "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "StadiumOrArena", "name": "SoFi Stadium",
                        "address": {"@type": "PostalAddress", "addressLocality": "Inglewood", "addressRegion": "CA", "addressCountry": "US"}},
           "organizer": {"@type": "SportsOrganization", "name": "NFL"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "SportEVLab", "item": WEB},
              {"@type": "ListItem", "position": 2, "name": X["otras"], "item": WEB + SLUG[lang].split("/")[0] + "/"},
              {"@type": "ListItem", "position": 3, "name": X["h1"], "item": url(lang)}]}]
    nfl = "picks/nfl-picks-today.html" if lang == "en" else "pronosticos/pronosticos-nfl-hoy.html"
    diario = "diario/en/" if lang == "en" else "diario/"
    cfg = {"lang": lang, "liga": "NFL", "archivos": ["equipos_nfl"], "otra": "/" + SLUG[olang] + ".html"}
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
<div class="sb-k" id="sb-k"><b id="sb-n">🏈</b><span id="sb-t">Super Bowl LXI · %(sbf)s · SoFi Stadium</span></div>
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
if(d>=1){n.textContent=d;t.textContent=X.c+" · %(sbf)s · SoFi Stadium";}
else if(d>=0&&Date.now()<k+5*3600000){n.textContent="🏆";t.textContent=X.h;}else{n.textContent="🏈";t.textContent=X.f;}})();</script>
<script src="/nav.js"></script>
<script src="/picks/landing.js"></script>
</body>
</html>
""" % {"lang": lang, "olang": olang, "t": escape(X["title"]), "d": escape(X["desc"]), "u": url(lang), "ou": url(olang),
       "uen": url("en"), "ld": json.dumps(ld, ensure_ascii=False), "css": CSS, "xcss": EXTRA_CSS, "tag": X["tag"],
       "h1": escape(X["h1"]), "lead": escape(X["lead"]), "premb": X["premb"], "freeb": X["freeb"], "nfl": nfl,
       "nflb": escape(X["nflb"]), "sbf": "Sun, Feb 14, 2027" if lang == "en" else "dom 14/02/2027",
       "picks_h": X["picks_h"], "carga": X["carga"],
       "tzs": ('<p class="lp-tz" id="lp-tzs">Game times: Eastern Time (ET).</p>' if lang == "en" else ""),
       "prem_h": X["prem_h"], "prem": escape(X["prem"]), "cal_h": X["cal_h"], "cab": cab, "filas": filas,
       "cal_n": escape(X["cal_n"]), "how_h": X["how_h"], "how": "".join("<div><p>%s</p></div>" % escape(x) for x in X["how"]),
       "faq_h": X["faq_h"], "faq": "".join("<div><b>%s</b><p>%s</p></div>" % (escape(q), escape(a)) for q, a in X["faq"]),
       "mas_h": X["mas_h"], "diario": diario, "diario_t": "Today's daily report" if lang == "en" else "Diario de hoy",
       "hub": SLUG[lang].split("/")[0], "otras": X["otras"], "ourl": SLUG[olang] + ".html", "otra": X["otra"],
       "fuente": escape(X["fuente"]), "rg": escape(X["rg"]), "cfg": json.dumps(cfg, ensure_ascii=False),
       "tx": json.dumps(textos, ensure_ascii=False), "sb": SB_ISO}
    ruta = os.path.join(RAIZ, SLUG[lang] + ".html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(h)
    return url(lang)


if __name__ == "__main__":
    for l in ("en", "es"):
        print(pagina(l))
