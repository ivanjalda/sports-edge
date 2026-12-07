# -*- coding: utf-8 -*-
"""MEJORA QUE APRENDE DE LA COMPETENCIA (semanal, solo fuentes publicas).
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
    json.dump(sal, open(os.path.join(RAIZ, "data", "competencia.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Competencia:", estado)


if __name__ == "__main__":
    main()
