# -*- coding: utf-8 -*-
"""Prepara la publicacion del dia para redes con datos REALES de la propia web (nada inventado):
elige una pagina del mapa del sitio (sitemap.xml), usa su titulo y descripcion y su enlace, y le pone el gancho
que el motor de viralidad elija hoy. Guarda publicaciones/ultima.json (lo lee c16_publicar.py). Solo biblioteca estandar.

Como elige la pagina (en este orden, nunca la de ayer ni las de los ultimos dias):
  1) paginas con fecha reciente (<lastmod> del mapa del sitio o, si no hay, fecha del ultimo cambio en git): la mas nueva primero;
  2) paginas prioritarias de venta (config «paginas_prioritarias» o la lista PRIORITARIAS de abajo), por orden;
  3) el resto, rotando (la que lleva mas tiempo sin salir; nunca por orden alfabetico fijo).
Lo ya publicado se apunta en data/contenido_historial.json."""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from html import unescape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c16_viralidad as V  # noqa: E402

HISTORIAL = os.path.join(RAIZ, "data", "contenido_historial.json")
ULTIMA = os.path.join(RAIZ, "publicaciones", "ultima.json")
DIAS_FRESCA = 2          # una pagina con fecha de hace <= 2 dias cuenta como «nueva»
PRIORITARIAS = ["premium.html", "guia.html", "estadisticas.html", "directo.html", "futbol.html", "tenis.html",
                "records.html", "aprender.html"]
EXCLUIR = ("legal", "cuenta", "privacidad", "cookies", "terminos", "404")


def _leer_json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def _limpia(url):
    return url.split("#")[0].split("?")[0].strip()


def paginas_nuevas(base):
    """Lista de (fecha 'AAAA-MM-DD' o '', url) del mapa del sitio, sin enlaces con ? o # repetidos."""
    try:
        x = open(os.path.join(RAIZ, "sitemap.xml"), encoding="utf-8").read()
    except Exception:
        return []
    vistos, out = set(), []
    for m in re.finditer(r"<url>(.*?)</url>", x, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", m.group(1))
        lm = re.search(r"<lastmod>([^<]+)</lastmod>", m.group(1))
        if not loc:
            continue
        u = _limpia(unescape(loc.group(1)))
        if u in vistos:
            continue
        vistos.add(u)
        out.append(((lm.group(1).strip()[:10] if lm else ""), u))
    return out


def _ruta_archivo(url, base):
    ruta = url.replace(base, "", 1) if url.startswith(base) else None
    if ruta is None:
        return None
    ruta = ruta.strip("/") or "index.html"
    if ruta.endswith("/") or not os.path.splitext(ruta)[1]:
        ruta = ruta.rstrip("/") + "/index.html"
    return ruta


def fecha_git(ruta):
    """Fecha del ultimo cambio del archivo en git (solo si el repositorio tiene historial completo); si no, ''."""
    try:
        if subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=RAIZ, capture_output=True,
                          text=True, timeout=20).stdout.strip() != "false":
            return ""
        return subprocess.run(["git", "log", "-1", "--format=%cs", "--", ruta], cwd=RAIZ, capture_output=True,
                              text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def leer_pagina(url, base):
    ruta = _ruta_archivo(url, base)
    if ruta is None:
        return None
    f = os.path.join(RAIZ, ruta)
    if not os.path.exists(f):
        return None
    h = open(f, encoding="utf-8", errors="ignore").read()
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
    lang = re.search(r"<html[^>]+lang=\"(\w\w)", h)
    return {"titulo": unescape(t.group(1).strip()) if t else "", "desc": unescape(d.group(1).strip()) if d else "",
            "lang": lang.group(1) if lang else "es"}


def elegir(candidatas, historial, ayer, hoy_s, prioritarias, fechas_git=None):
    """candidatas: lista de (fecha_lastmod, url). historial: lista de {'fecha','url'}. Devuelve la url elegida o None.
    Regla dura: nunca la misma pagina que ayer (ni la ultima publicada en un dia anterior)."""
    fechas_git = fechas_git or {}
    previos = [h for h in historial if h.get("fecha", "") < hoy_s]
    prohibidas = set(x for x in [ayer] if x)
    if previos:
        prohibidas.add(previos[-1]["url"])
    n = len(candidatas)
    k = max(0, min(10, n - 2))                      # cuantas de las ultimas se evitan en la primera pasada
    recientes = set(h["url"] for h in previos[-k:]) if k else set()
    ultima_vez = {}
    for h in previos:
        ultima_vez[h["url"]] = h.get("fecha", "")
    corte = (datetime.strptime(hoy_s, "%Y-%m-%d") - timedelta(days=DIAS_FRESCA)).strftime("%Y-%m-%d")

    def clave(c):
        lm, u = c
        fecha = lm or fechas_git.get(u, "")
        if fecha and fecha >= corte and fecha <= hoy_s:
            return (0, "".join(chr(255 - ord(ch)) for ch in fecha), u)   # fecha mas nueva primero
        ruta = u.rsplit("/", 1)[-1] if "/" in u else u
        pri = [p for p in prioritarias if u.endswith("/" + p) or u.endswith(p)]
        if pri:
            return (1, "%03d" % prioritarias.index(pri[0]), u)
        rot = hashlib.sha1((u + hoy_s).encode()).hexdigest()
        return (2, ultima_vez.get(u, "") + "|" + rot, u)   # nunca salidas primero (''), luego la mas antigua

    for pool in ([c for c in candidatas if c[1] not in prohibidas and c[1] not in recientes],
                 [c for c in candidatas if c[1] not in prohibidas]):
        if pool:
            return sorted(pool, key=clave)[0][1]
    return None


def main():
    cfg = V.config()
    base = cfg.get("url", "").rstrip("/") + "/"
    hoy = datetime.now(timezone.utc)
    hoy_s = os.environ.get("C16_HOY") or hoy.strftime("%Y-%m-%d")
    prio = cfg.get("paginas_prioritarias") or PRIORITARIAS
    historial = _leer_json(HISTORIAL, [])
    if not isinstance(historial, list):
        historial = []
    ult = _leer_json(ULTIMA, {})
    ayer = ult.get("plan", "") if ult.get("fecha", "") < hoy_s else ""
    cands, datos_pag, fgit = [], {}, {}
    for lm, url in paginas_nuevas(base):
        if url.rstrip("/") == base.rstrip("/"):
            continue
        if any(x in url.lower() for x in EXCLUIR):
            continue
        p = leer_pagina(url, base)
        if p and p["titulo"]:
            cands.append((lm, url))
            datos_pag[url] = p
            if not lm:
                fgit[url] = fecha_git(_ruta_archivo(url, base))
    url = elegir(cands, historial, ayer, hoy_s, prio, fgit)
    if not url:
        print("No hay pagina nueva para publicar (nada que no se repita).")
        return
    p = datos_pag[url]
    texto = ("%s\n\n%s\n\n👉 %s?utm_content=@@ID@@" % (p["titulo"], p["desc"], url)).replace("\n\n\n", "\n\n")
    datos = {"fecha": hoy_s, "plan": url, "imagen_url": cfg.get("imagen", ""),
             "enlace_es": url if p["lang"] == "es" else "", "enlace_en": url if p["lang"] != "es" else ""}
    datos["es" if p["lang"] == "es" else "en"] = texto + "\n\n" + cfg.get("etiquetas", "")
    V.aplicar(datos, hoy_s.replace("-", ""), datetime.strptime(hoy_s, "%Y-%m-%d").timetuple().tm_yday, False)
    for k in ("es", "en"):
        if datos.get(k):
            datos[k] = datos[k].replace("@@ID@@", datos["id_viral"])
    os.makedirs(os.path.join(RAIZ, "publicaciones"), exist_ok=True)
    with open(ULTIMA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    historial = [h for h in historial if h.get("fecha") != hoy_s] + [{"fecha": hoy_s, "url": url}]
    os.makedirs(os.path.dirname(HISTORIAL), exist_ok=True)
    with open(HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(historial[-60:], f, ensure_ascii=False, indent=1)
    print("Publicacion preparada:", url, "· gancho:", datos.get("gancho"))


if __name__ == "__main__":
    main()
