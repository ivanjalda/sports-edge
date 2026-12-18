# -*- coding: utf-8 -*-
"""SportEVLab - genera las paginas de busqueda en ingles (picks/) y espanol (pronosticos/) para lo que
busca la gente en EE. UU. y en espanol: «NFL picks today», «pronosticos NBA hoy»...
Las paginas son fijas (texto, preguntas frecuentes, datos para Google) y los pronosticos se cargan solos
en el navegador desde data/*.json, que el motor actualiza varias veces al dia (picks/landing.js).
Uso: python3 scripts/paginas_busqueda.py  (vuelve a escribir las paginas; no toca nada mas)."""
import json
import os
from html import escape

WEB = "https://sportevlab.com/"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LIGAS = [
    # clave, archivos, futbol(ligas), EN slug, ES slug, EN nombre, ES nombre, icono, pagina del deporte
    ("nfl", ["equipos_nfl"], None, "nfl-picks-today", "pronosticos-nfl-hoy", "NFL", "NFL", "🏈", "equipos.html?dep=americano"),
    ("nba", ["equipos_nba"], None, "nba-picks-today", "pronosticos-nba-hoy", "NBA", "NBA", "🏀", "equipos.html?dep=baloncesto"),
    ("ncaab", ["equipos_ncaab"], None, "college-basketball-picks-today", "pronosticos-baloncesto-universitario-ncaa",
     "College Basketball", "baloncesto universitario (NCAA)", "🏀", "equipos.html?dep=baloncesto"),
    ("ncaaf", ["equipos_ncaaf"], None, "college-football-picks-today", "pronosticos-futbol-americano-universitario-ncaa",
     "College Football", "fútbol americano universitario (NCAA)", "🏈", "equipos.html?dep=americano"),
    ("nhl", ["equipos_nhl"], None, "nhl-picks-today", "pronosticos-nhl-hoy", "NHL", "NHL", "🏒", "equipos.html?dep=hockey"),
    ("mlb", ["equipos_mlb"], None, "mlb-picks-today", "pronosticos-mlb-hoy", "MLB", "MLB (béisbol)", "⚾", "equipos.html?dep=beisbol"),
    ("ufc", ["equipos_ufc"], None, "ufc-picks", "pronosticos-ufc", "UFC", "UFC", "🥋", "equipos.html?dep=mma"),
    ("soccer", [], ["MLS", "Premier League", "LaLiga", "Serie A", "Bundesliga", "Ligue 1", "Championship", "Eredivisie",
                    "Primeira Liga", "Liga Profesional"],
     "soccer-picks-today", "pronosticos-futbol-hoy", "Soccer", "fútbol", "⚽", "futbol.html"),
]

TXT = {
    "en": {
        "title": "%s Picks Today: Free Predictions & Win Probabilities | SportEVLab",
        "desc": "Free %s picks for today and the next 3 days with the win probability from our data model, the best odds "
                "found and our full public record of hits and misses. No guarantees, no hype.",
        "h1": "%s picks today",
        "lead": "Free %s predictions with the win probability our model gives each side, the best odds we found and our "
                "live record. Every pick is saved before the game and never edited.",
        "how_h": "How we make our %s picks",
        "how": ["We rate every team with an Elo-style model built only from real results: who they beat, where and how recently.",
                "We add home advantage, rest and recent form, and test the model on past seasons it has never seen.",
                "We compare our probability with the betting market and publish the best odds we find.",
                "Every pick and every result stays on the site. Our live record is the number that counts."],
        "faq_h": "Frequently asked questions",
        "faq": [("Are these %s picks free?", "Yes. You see the clearest picks of the day for free, and with a free account you see "
                 "all of them on the web. Premium (€5 a month) sends every pick to your private Telegram and your inbox."),
                ("How accurate are your %s predictions?", "Our live record for each league is shown on this page and on the "
                 "Statistics page, with every hit and every miss. Picking the favourite is not the same as making money betting: "
                 "we promise no profits."),
                ("Do you take bets?", "No. SportEVLab is not a sportsbook. We only publish probabilities. If you bet, do it "
                 "legally, responsibly and only if you are of age (21+ in most US states).")],
        "prem_h": "💎 Every pick, every morning, in your Telegram",
        "prem": "Premium: all predictions across 12 sports, your personal Telegram with the picks for your sports, live results "
                "and a daily email. Cancel any time.",
        "premb": "See Premium", "freeb": "Create a free account", "allb": "All %s games and stats",
        "rg": "21+ (18+ where permitted). Probabilities are statistical estimates, not guarantees. Gambling problem? "
              "Call or text 1-800-GAMBLER.",
        "otras": "More free picks", "hub_t": "Free Sports Picks Today: NFL, NBA, College Basketball, NHL, UFC & Soccer | SportEVLab",
        "hub_h1": "Free sports picks today", "hub_d": "Free picks and win probabilities for NFL, NBA, college basketball, college "
        "football, NHL, MLB, UFC and soccer, with our full public record of hits and misses.",
        "otra_lang": "En español", "carga": "Loading today's picks…",
    },
    "es": {
        "title": "Pronósticos %s hoy: gratis, con probabilidades reales | SportEVLab",
        "desc": "Pronósticos de %s gratis para hoy y los próximos 3 días con la probabilidad de victoria de nuestro modelo, "
                "la mejor cuota encontrada y nuestro historial público de aciertos y fallos. Sin promesas de ganancias.",
        "h1": "Pronósticos de %s hoy",
        "lead": "Pronósticos de %s gratis con la probabilidad que nuestro modelo da a cada equipo, la mejor cuota encontrada "
                "(decimal y americana) y nuestro acierto en directo. Cada pronóstico se guarda antes del partido y no se cambia.",
        "how_h": "Cómo hacemos los pronósticos de %s",
        "how": ["Valoramos a cada equipo con un modelo tipo Elo hecho solo con resultados reales: a quién gana, dónde y cuándo.",
                "Sumamos la ventaja de jugar en casa, el descanso y la forma reciente, y lo probamos con temporadas que el modelo no ha visto.",
                "Comparamos nuestra probabilidad con el mercado de apuestas y publicamos la mejor cuota que encontramos.",
                "Cada pronóstico y cada resultado se quedan en la web. Lo que cuenta es nuestro acierto en directo."],
        "faq_h": "Preguntas frecuentes",
        "faq": [("¿Son gratis estos pronósticos de %s?", "Sí. Los más claros del día se ven gratis y, con una cuenta gratis, "
                 "todos en la web. Premium (5 € al mes) te manda cada pronóstico a tu Telegram privado y a tu correo."),
                ("¿Cuánto aciertan vuestros pronósticos de %s?", "El acierto en directo de cada liga está en esta página y en "
                 "Estadísticas, con cada acierto y cada fallo. Acertar el favorito no es lo mismo que ganar dinero apostando: "
                 "no prometemos ganancias."),
                ("¿Aceptáis apuestas?", "No. SportEVLab no es una casa de apuestas: solo publicamos probabilidades. Si apuestas, "
                 "hazlo de forma legal y responsable y solo si tienes la edad (21+ en la mayoría de EE. UU., 18+ en España).")],
        "prem_h": "💎 Todos los pronósticos, cada mañana, en tu Telegram",
        "prem": "Premium: todos los pronósticos de 12 deportes, tu Telegram personal con los de tus deportes, resultados en "
                "directo y correo diario. Cancelas cuando quieras.",
        "premb": "Ver Premium", "freeb": "Crear cuenta gratis", "allb": "Todos los partidos y estadísticas de %s",
        "rg": "Solo +18 (21+ en la mayoría de EE. UU.). Las probabilidades son estimaciones, no garantías. ¿Problemas con el juego? "
              "EE. UU.: 1-800-GAMBLER · España: 900 200 225.",
        "otras": "Más pronósticos gratis", "hub_t": "Pronósticos deportivos gratis hoy: NFL, NBA, NHL, UFC y fútbol | SportEVLab",
        "hub_h1": "Pronósticos deportivos gratis hoy", "hub_d": "Pronósticos gratis y probabilidades de NFL, NBA, baloncesto "
        "universitario, fútbol americano universitario, NHL, MLB, UFC y fútbol, con nuestro historial público de aciertos y fallos.",
        "otra_lang": "In English", "carga": "Cargando los pronósticos de hoy…",
    },
}
CARPETA = {"en": "picks", "es": "pronosticos"}

CSS = """:root{--bg:#0b0f17;--card:#121826;--card2:#0f1522;--line:#1f2937;--txt:#e5e7eb;--mut:#8b95a7;--acc:#22c55e;--blue:#38bdf8;--gold:#e9b949}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6}
main{padding:22px 28px 10px}
.lp-hero{display:grid;grid-template-columns:1.5fr 1fr;gap:22px;align-items:center;background:radial-gradient(1100px 380px at 0% 0%,rgba(34,197,94,.13),transparent 60%),radial-gradient(800px 380px at 100% 100%,rgba(233,185,73,.12),transparent 60%),var(--card);border:1px solid var(--line);border-radius:18px;padding:28px 32px}
.lp-tag{display:inline-block;background:rgba(56,189,248,.12);color:var(--blue);border:1px solid rgba(56,189,248,.3);border-radius:20px;padding:3px 12px;font-size:12.5px;font-weight:800;letter-spacing:.6px;text-transform:uppercase}
h1{font-size:36px;line-height:1.12;margin:10px 0 8px;letter-spacing:-.4px}.lp-lead{color:var(--mut);font-size:16.5px;margin:0}
.lp-cta{display:flex;flex-direction:column;gap:10px}
.lp-cta a{display:block;text-align:center;border-radius:12px;padding:13px 18px;font-weight:800;text-decoration:none}
.lp-cta .p{background:var(--gold);color:#1a1300}.lp-cta .f{border:1px solid var(--line);color:var(--txt)}
.lp-cta .f:hover{border-color:var(--acc)}
.lp-k{background:var(--card);border:1px solid rgba(34,197,94,.45);border-radius:14px;padding:14px 18px;margin:16px 0;display:flex;gap:14px;align-items:center}
.lp-k b{font-size:28px}.lp-k span{color:var(--mut)}
h2{font-size:15px;text-transform:uppercase;letter-spacing:.8px;color:var(--blue);margin:26px 0 12px}
.lp-t{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.lp-t th,.lp-t td{padding:12px 16px;border-bottom:1px solid var(--line);text-align:left;font-size:15px;vertical-align:top}
.lp-t th{background:var(--card2);color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.6px}
.lp-t tr:last-child td{border-bottom:0}.lp-t small{color:var(--mut)}.lp-h{color:var(--mut);white-space:nowrap}
.lp-p{text-align:right;font-weight:900;color:var(--acc);white-space:nowrap}.lp-lock td{filter:blur(4px);user-select:none}
.lp-more{margin-top:10px;color:var(--gold);font-weight:700}.lp-more a{color:var(--blue)}.lp-tz,.lp-none{color:var(--mut);font-size:13px}
.lp-u{list-style:none;margin:0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:14px}
.lp-u li{display:flex;justify-content:space-between;gap:12px;padding:10px 16px;border-bottom:1px solid var(--line);font-size:14px}.lp-u li:last-child{border-bottom:0}
.lp-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.lp-g div,.lp-g a{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--txt);text-decoration:none}
.lp-g a:hover{border-color:var(--acc)}.lp-g p{margin:4px 0 0;color:var(--mut);font-size:14px}
.lp-prem{margin:24px 0;background:linear-gradient(135deg,rgba(233,185,73,.16),rgba(34,197,94,.1));border:1px solid rgba(233,185,73,.4);border-radius:16px;padding:22px 26px;display:flex;justify-content:space-between;align-items:center;gap:18px;flex-wrap:wrap}
.lp-prem b{font-size:19px}.lp-prem p{margin:4px 0 0;color:var(--mut)}
.lp-prem a{border-radius:12px;padding:13px 22px;font-weight:800;text-decoration:none;background:var(--gold);color:#1a1300}
.lp-rg{color:var(--mut);font-size:13px;margin-top:20px}
footer{color:var(--mut);font-size:12px;padding:24px;text-align:center;border-top:1px solid var(--line);margin-top:30px}
@media(max-width:820px){main{padding:14px}.lp-hero{grid-template-columns:1fr;padding:22px}h1{font-size:28px}.lp-t th,.lp-t td{padding:10px;font-size:13.5px}}
@media(max-width:520px){.lp-t th,.lp-t td{padding:9px 7px;font-size:13px}.lp-h{white-space:normal;width:22%}.lp-t td{overflow-wrap:anywhere}}"""



# Enlace al diario del dia (mas paginas vistas por visita y mas ocasiones de ver Premium)
DIARIO = {"en": ("diario/en/", "📰 Today's daily report", "Top picks of the day, yesterday's results and our live accuracy on one page."),
          "es": ("diario/", "📰 Diario de hoy", "Los favoritos del día, los resultados de ayer y nuestro acierto en directo en una página.")}


# Pagina de temporada de la NFL (scripts/pagina_nfl_playoffs.py): enlazada desde la pagina NFL y los indices
PLAYOFFS = {"en": ("picks/nfl-playoff-super-bowl-picks.html", "🏆 NFL playoff &amp; Super Bowl LXI picks",
                   "Playoff schedule from Wild Card weekend (Jan 16-18) to Super Bowl LXI on Feb 14, 2027, with free picks."),
            "es": ("pronosticos/pronosticos-playoffs-nfl-super-bowl.html", "🏆 Pronósticos playoffs NFL y Super Bowl LXI",
                   "Calendario con hora de España, del Wild Card (16-18 de enero) a la Super Bowl LXI del 14 de febrero de 2027.")}


def diario_tarjeta(lang):
    u, b, t = DIARIO[lang]
    return '<a href="%s"><b>%s</b><p>%s</p></a>' % (u, b, t)


def diario_enlace(lang):
    u, b, _ = DIARIO[lang]
    return '<a href="%s">%s</a>' % (u, b)


def url(lang, slug):
    return WEB + CARPETA[lang] + "/" + slug + ".html"


def pagina(lang, liga):
    clave, archivos, futbol, sen, ses, nen, nes, ic, dep = liga
    T = TXT[lang]
    nombre = nen if lang == "en" else nes
    slug, otro = (sen, ses) if lang == "en" else (ses, sen)
    olang = "es" if lang == "en" else "en"
    titulo = T["title"] % nombre if lang == "en" else T["title"] % nombre
    desc = T["desc"] % nombre
    faq = [(q % nombre if "%s" in q else q, a) for q, a in T["faq"]]
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "SportEVLab", "item": WEB},
              {"@type": "ListItem", "position": 2, "name": T["otras"], "item": WEB + CARPETA[lang] + "/"},
              {"@type": "ListItem", "position": 3, "name": T["h1"] % nombre, "item": url(lang, slug)}]}]
    cfg = {"lang": lang, "liga": nen, "archivos": archivos, "otra": "/" + CARPETA[olang] + "/" + otro + ".html"}
    if futbol:
        cfg["futbol"] = True
        cfg["ligas"] = futbol
    otras = ('<a href="%s">%s</a>' % PLAYOFFS[lang][:2] if clave == "nfl" else "") + "".join('<a href="%s/%s.html">%s %s</a>' % (CARPETA[lang], (l[3] if lang == "en" else l[4]), l[7],
                    escape((T["h1"] % (l[5] if lang == "en" else l[6])))) for l in LIGAS if l[0] != clave) + diario_enlace(lang)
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
<style>%(css)s</style>
</head>
<body>
<header id="top"></header>
<main>
<section class="lp-hero"><div><span class="lp-tag">%(ic)s %(nen)s · SportEVLab</span><h1>%(h1)s</h1><p class="lp-lead">%(lead)s</p></div>
<div class="lp-cta"><a class="p" href="premium.html">%(premb)s</a><a class="f" href="cuenta.html">%(freeb)s</a><a class="f" href="%(dep)s">%(allb)s</a></div></section>
<div id="lp-rec"></div>
<h2>%(ic)s %(h1)s</h2>
<div id="lp-picks"><p class="lp-none">%(carga)s</p></div>%(tzs)s
<div class="lp-prem"><div><b>%(prem_h)s</b><p>%(prem)s</p></div><a href="premium.html">%(premb)s</a></div>
<div id="lp-ult"></div>
<h2>%(how_h)s</h2>
<div class="lp-g">%(how)s</div>
<h2>%(faq_h)s</h2>
<div class="lp-g">%(faq)s</div>
<h2>%(otras)s</h2>
<div class="lp-g">%(otrasl)s<a href="%(ourl)s">🌐 %(otra_lang)s</a></div>
<p class="lp-rg">🔞 %(rg)s</p>
</main>
<footer>© SportEVLab · Community16 LLC · <a href="legal.html" style="color:var(--blue)">Legal</a> · contacto@sportevlab.com</footer>
<script>window.LANDING=%(cfg)s;</script>
<script src="/nav.js"></script>
<script src="/picks/landing.js"></script>
</body>
</html>
""" % {"lang": lang, "olang": olang, "t": escape(titulo), "d": escape(desc), "u": url(lang, slug), "ou": url(olang, otro),
       "uen": url("en", sen), "ld": json.dumps(ld, ensure_ascii=False), "css": CSS, "ic": ic, "nen": escape(nen),
       "h1": escape(T["h1"] % nombre), "lead": escape(T["lead"] % nombre), "premb": T["premb"], "freeb": T["freeb"],
       "dep": dep, "allb": escape(T["allb"] % nombre), "carga": T["carga"], "tzs": ('<p class="lp-tz" id="lp-tzs">Game times: Eastern Time (ET).</p>' if lang == "en" else ""), "prem_h": T["prem_h"], "prem": T["prem"],
       "how_h": escape(T["how_h"] % nombre), "how": "".join("<div><p>%s</p></div>" % escape(x) for x in T["how"]),
       "faq_h": T["faq_h"], "faq": "".join("<div><b>%s</b><p>%s</p></div>" % (escape(q), escape(a)) for q, a in faq),
       "otras": T["otras"], "otrasl": otras, "ourl": CARPETA[olang] + "/" + otro + ".html", "otra_lang": T["otra_lang"],
       "rg": escape(T["rg"]), "cfg": json.dumps(cfg, ensure_ascii=False)}
    ruta = os.path.join(RAIZ, CARPETA[lang], slug + ".html")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(h)
    return url(lang, slug)


def indice(lang):
    T = TXT[lang]
    olang = "es" if lang == "en" else "en"
    tarjetas = '<a href="%s"><b>%s</b><p>%s</p></a>' % PLAYOFFS[lang] + "".join('<a href="%s/%s.html"><b>%s %s</b><p>%s</p></a>' % (
        CARPETA[lang], l[3] if lang == "en" else l[4], l[7], escape(T["h1"] % (l[5] if lang == "en" else l[6])),
        escape((T["desc"] % (l[5] if lang == "en" else l[6]))[:120] + "…")) for l in LIGAS) + diario_tarjeta(lang)
    h = """<!DOCTYPE html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><base href="/">
<title>%(t)s</title><meta name="description" content="%(d)s"><link rel="canonical" href="%(u)s">
<link rel="alternate" hreflang="%(lang)s" href="%(u)s"><link rel="alternate" hreflang="%(olang)s" href="%(ou)s">
<link rel="icon" href="/favicon.ico" sizes="48x48"><meta name="theme-color" content="#0b0f17">
<meta property="og:title" content="%(t)s"><meta property="og:description" content="%(d)s"><meta property="og:image" content="https://sportevlab.com/img/og-image.jpg"><meta name="twitter:card" content="summary_large_image">
<style>%(css)s</style></head><body><header id="top"></header><main>
<section class="lp-hero"><div><span class="lp-tag">SportEVLab</span><h1>%(h1)s</h1><p class="lp-lead">%(d)s</p></div>
<div class="lp-cta"><a class="p" href="premium.html">%(premb)s</a><a class="f" href="cuenta.html">%(freeb)s</a></div></section>
<div id="lp-dest"></div>
<h2>%(h1)s</h2><div class="lp-g">%(tar)s<a href="%(oc)s/">🌐 %(ol)s</a></div>
<p class="lp-rg">🔞 %(rg)s</p></main>
<footer>© SportEVLab · Community16 LLC · <a href="legal.html" style="color:var(--blue)">Legal</a></footer>
<script src="/nav.js"></script><script>window.setLang=function(l){ if(l!=="%(lang)s") location.href="/%(oc)s/"; }; if(window.navRender) navRender("%(lang)s","diario");
/* «Lo mas buscado hoy»: orden que calcula cada dia el motor de competencia (data/destacados.json) */
fetch("data/destacados.json?v="+Date.now()).then(function(r){ return r.ok?r.json():null; }).then(function(d){
  if(!d||!d.destacados||!d.destacados.length) return;
  var n={nfl:"NFL",nba:"NBA",ncaab:"%(ncaab)s",ncaaf:"%(ncaaf)s",nhl:"NHL",mlb:"MLB",ufc:"UFC",soccer:"%(soccer)s"};
  document.getElementById("lp-dest").innerHTML='<h2>%(dest)s</h2><div class="lp-g">'+d.destacados.map(function(x){
    return '<a href="'+x["%(lang)s"]+'"><b>🔥 '+(n[x.liga]||x.liga)+'</b><p>%(destp)s</p></a>'; }).join("")+'</div>';
}).catch(function(){});</script>
</body></html>
""" % {"lang": lang, "olang": olang, "t": escape(T["hub_t"]), "d": escape(T["hub_d"]), "u": WEB + CARPETA[lang] + "/",
       "ou": WEB + CARPETA[olang] + "/", "css": CSS, "h1": escape(T["hub_h1"]), "premb": T["premb"], "freeb": T["freeb"],
       "tar": tarjetas, "oc": CARPETA[olang], "ol": T["otra_lang"], "rg": escape(T["rg"]),
       "ncaab": "College Basketball" if lang == "en" else "Baloncesto NCAA",
       "ncaaf": "College Football" if lang == "en" else "Fútbol americano NCAA",
       "soccer": "Soccer" if lang == "en" else "Fútbol",
       "dest": "Most searched today" if lang == "en" else "Lo más buscado hoy",
       "destp": "Picks for today →" if lang == "en" else "Pronósticos de hoy →"}
    with open(os.path.join(RAIZ, CARPETA[lang], "index.html"), "w", encoding="utf-8") as f:
        f.write(h)
    return WEB + CARPETA[lang] + "/"


def main():
    urls = []
    for lang in ("en", "es"):
        for l in LIGAS:
            urls.append(pagina(lang, l))
        urls.append(indice(lang))
    print("\n".join(urls))


if __name__ == "__main__":
    main()
