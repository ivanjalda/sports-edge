# -*- coding: utf-8 -*-
"""Prepara la publicacion del dia para redes con datos REALES de la propia web (nada inventado):
toma la pagina mas nueva del mapa del sitio (sitemap.xml), usa su titulo y descripcion y su enlace, y le pone el gancho
que el motor de viralidad elija hoy. Guarda publicaciones/ultima.json (lo lee c16_publicar.py). Solo biblioteca estandar."""
import json
import os
import re
import sys
from datetime import datetime, timezone
from html import unescape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c16_viralidad as V  # noqa: E402


def paginas_nuevas(base):
    try:
        x = open(os.path.join(RAIZ, "sitemap.xml"), encoding="utf-8").read()
    except Exception:
        return []
    out = []
    for m in re.finditer(r"<url>(.*?)</url>", x, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", m.group(1))
        lm = re.search(r"<lastmod>([^<]+)</lastmod>", m.group(1))
        if loc:
            out.append((lm.group(1) if lm else "", loc.group(1).strip()))
    return sorted(out, reverse=True)


def leer_pagina(url, base):
    ruta = url.replace(base, "", 1) if url.startswith(base) else None
    if ruta is None:
        return None
    ruta = ruta.strip("/") or "index.html"
    if ruta.endswith("/") or not os.path.splitext(ruta)[1]:
        ruta = ruta.rstrip("/") + "/index.html"
    f = os.path.join(RAIZ, ruta)
    if not os.path.exists(f):
        return None
    h = open(f, encoding="utf-8", errors="ignore").read()
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
    lang = re.search(r"<html[^>]+lang=\"(\w\w)", h)
    return {"titulo": unescape(t.group(1).strip()) if t else "", "desc": unescape(d.group(1).strip()) if d else "",
            "lang": lang.group(1) if lang else "es"}


def main():
    cfg = V.config()
    base = cfg.get("url", "").rstrip("/") + "/"
    hoy = datetime.now(timezone.utc)
    pag = None
    for lm, url in paginas_nuevas(base)[:40]:
        p = leer_pagina(url, base)
        if p and p["titulo"] and not url.rstrip("/") == base.rstrip("/"):
            pag = (url, p)
            break
    if not pag:
        print("No hay pagina nueva para publicar.")
        return
    url, p = pag
    texto = ("%s\n\n%s\n\n👉 %s?utm_content=@@ID@@" % (p["titulo"], p["desc"], url)).replace("\n\n\n", "\n\n")
    datos = {"fecha": hoy.strftime("%Y-%m-%d"), "plan": url, "imagen_url": cfg.get("imagen", ""),
             "enlace_es": url if p["lang"] == "es" else "", "enlace_en": url if p["lang"] != "es" else ""}
    datos["es" if p["lang"] == "es" else "en"] = texto + "\n\n" + cfg.get("etiquetas", "")
    V.aplicar(datos, hoy.strftime("%Y%m%d"), hoy.timetuple().tm_yday, False)
    for k in ("es", "en"):
        if datos.get(k):
            datos[k] = datos[k].replace("@@ID@@", datos["id_viral"])
    os.makedirs(os.path.join(RAIZ, "publicaciones"), exist_ok=True)
    with open(os.path.join(RAIZ, "publicaciones", "ultima.json"), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print("Publicacion preparada:", url, "· gancho:", datos.get("gancho"))


if __name__ == "__main__":
    main()
