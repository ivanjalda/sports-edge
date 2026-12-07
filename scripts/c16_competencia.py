# -*- coding: utf-8 -*-
"""MEJORA QUE APRENDE DE LA COMPETENCIA (diaria, solo fuentes publicas).
Lee SOLO la portada publica de los competidores que figuran en data/c16_config.json ("competidores"), respetando su robots.txt,
con un User-Agent claro y una sola peticion por sitio. Extrae titulos, descripcion y encabezados (lo que cualquiera ve) y los compara
con los de nuestra portada: guarda en data/competencia.json los temas que ELLOS destacan y nosotros no. No copia textos ni imagenes.
Solo propone ideas (data/competencia.json); nada se cambia en la web sin pasar por los motores y el veto."""
import json
import os
import re
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from html import unescape
from urllib.parse import urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Community16Bot/1.0 (analisis de portadas publicas; contacto: ver web)"
PARADAS = set("de la el los las y en que para con por un una the and for with your you our to of in is are on a an it from this that more get all".split())


def palabras(texto):
    return {w for w in re.findall(r"[a-záéíóúñü]{4,}", texto.lower()) if w not in PARADAS}


def extraer(html):
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    d = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html)
    hs = [unescape(re.sub(r"<[^>]+>", "", h)).strip() for h in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", html, re.S)]
    return {"titulo": unescape(t.group(1).strip()) if t else "", "desc": unescape(d.group(1)) if d else "", "encabezados": [h for h in hs if h][:12]}


def permitido(url):
    try:
        u = urlparse(url)
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url("%s://%s/robots.txt" % (u.scheme, u.netloc))
        rp.read()
        return rp.can_fetch(UA, url)
    except Exception:
        return False


def comparar(propio, ajenos):
    mias = palabras(" ".join([propio["titulo"], propio["desc"]] + propio["encabezados"]))
    cont = {}
    for a in ajenos:
        for w in palabras(" ".join([a["titulo"], a["desc"]] + a["encabezados"])):
            cont[w] = cont.get(w, 0) + 1
    falta = sorted([(n, w) for w, n in cont.items() if w not in mias], reverse=True)
    return [w for n, w in falta[:15]]


# Mejora que se aplica sola y sin riesgo: si la competencia destaca hoy una liga que nosotros cubrimos,
# esa pagina de busqueda sube al primer puesto de «Lo mas buscado hoy» en las paginas indice (picks/ y pronosticos/).
# Solo se reordenan enlaces a paginas que ya existen: no se escribe texto nuevo ni se copia nada ajeno.
LIGAS = [
    ("nfl", ("nfl", "football", "super", "bowl", "week"), "nfl-picks-today", "pronosticos-nfl-hoy"),
    ("nba", ("nba", "basketball"), "nba-picks-today", "pronosticos-nba-hoy"),
    ("ncaab", ("college", "ncaa", "ncaab", "march", "madness"), "college-basketball-picks-today",
     "pronosticos-baloncesto-universitario-ncaa"),
    ("ncaaf", ("cfb", "ncaaf", "bowl", "playoff"), "college-football-picks-today", "pronosticos-futbol-americano-universitario-ncaa"),
    ("nhl", ("nhl", "hockey"), "nhl-picks-today", "pronosticos-nhl-hoy"),
    ("mlb", ("mlb", "baseball"), "mlb-picks-today", "pronosticos-mlb-hoy"),
    ("ufc", ("ufc", "mma", "fight", "fights"), "ufc-picks", "pronosticos-ufc"),
    ("soccer", ("soccer", "premier", "league", "liga", "champions", "football", "mls"), "soccer-picks-today", "pronosticos-futbol-hoy"),
]


def aplicar(ajenos):
    """Puntua cada liga por las veces que la competencia la destaca hoy y guarda el orden en data/destacados.json."""
    texto = " ".join(" ".join([a["titulo"], a["desc"]] + a["encabezados"]) for a in ajenos).lower()
    pal = re.findall(r"[a-z]{3,}", texto)
    puntos = []
    for clave, claves, en, es in LIGAS:
        n = sum(pal.count(k) for k in claves)
        puntos.append((n, clave, en, es))
    puntos.sort(key=lambda x: -x[0])
    destacados = [{"liga": c, "en": "picks/%s.html" % en, "es": "pronosticos/%s.html" % es, "menciones": n}
                  for n, c, en, es in puntos if n > 0][:4]
    sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "destacados": destacados,
           "nota": "Orden de «Lo mas buscado hoy» segun lo que destaca la competencia en sus portadas publicas."}
    json.dump(sal, open(os.path.join(RAIZ, "data", "destacados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return destacados


def main():
    cfg = json.load(open(os.path.join(RAIZ, "data", "c16_config.json"), encoding="utf-8"))
    html = open(os.path.join(RAIZ, "index.html"), encoding="utf-8", errors="ignore").read()
    propio = extraer(html)
    ajenos, estado = [], {}
    for url in cfg.get("competidores", []):
        if not permitido(url):
            estado[url] = "no permitido por robots.txt o no accesible"
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            a = extraer(urllib.request.urlopen(req, timeout=30).read(400000).decode("utf-8", "ignore"))
            ajenos.append(a)
            estado[url] = "leido"
        except Exception as ex:
            estado[url] = "error: " + str(ex)[:60]
    sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "fuentes": estado, "temas_que_ellos_destacan_y_nosotros_no": comparar(propio, ajenos) if ajenos else [],
           "nota": "Ideas para revisar; no se copia contenido ajeno."}
    os.makedirs(os.path.join(RAIZ, "data"), exist_ok=True)
    if ajenos:
        sal["mejora_aplicada"] = [d["liga"] for d in aplicar(ajenos)]
        print("Competencia: mejora aplicada (orden de lo mas buscado hoy):", sal["mejora_aplicada"])
    json.dump(sal, open(os.path.join(RAIZ, "data", "competencia.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Competencia:", estado)


if __name__ == "__main__":
    main()
