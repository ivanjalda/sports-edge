# -*- coding: utf-8 -*-
"""Auditorías comunes de calidad, SEO técnico, cumplimiento y salud (solo lectura, salvo alt de imágenes, sitemap y llms.txt).
Se parametrizan con perfil.CFG; cada negocio tiene su propia copia y sus propios datos."""
import hashlib
import html
import json
import os
import re
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

from base import HOY, PII_RE, claims_ok, esc, meta_desc, motor, rotar, texto_plano, titulo_de
from perfil import CFG, EMAIL, R, REPO, SITE

SKIP = tuple(CFG.get("SKIP", ("googleca", "kit", "tests", "asistente")))


def _pag(ctx):
    """Páginas de contenido (sin verificaciones de Google, herramientas ni páginas noindex)."""
    c = ctx._cache.get("pag_contenido")
    if c is None:
        c = {}
        for r, h in ctx.paginas().items():
            if r.startswith(SKIP) or re.match(r"[0-9a-f]{20,}", r):
                continue
            if r != "index.html" and re.search(r'(?i)<meta[^>]+name=["\']robots["\'][^>]+noindex', h):
                continue
            c[r] = h
        ctx._cache["pag_contenido"] = c
    return c


def _todas(ctx):
    return ctx.paginas()


def _links(h):
    return re.findall(r'(?is)<a\b[^>]*?href=["\']([^"\']+)["\']', h)


def _destino(rel, l):
    """Ruta interna a la que apunta un enlace desde la página rel (o None si es externo/ancla)."""
    if re.match(r"(?i)(https?:|mailto:|tel:|javascript:|data:|#|//)", l):
        if l.startswith(SITE):
            l = l[len(SITE):] or "/"
        else:
            return None
    l = l.split("#")[0].split("?")[0]
    if not l:
        return None
    t = l.lstrip("/") if l.startswith("/") else os.path.normpath(os.path.join(os.path.dirname(rel), l)).replace("\\", "/")
    if t in ("", "."):
        t = "index.html"
    if t.endswith("/"):
        t += "index.html"
    return t


def _existe(ctx, t):
    return ctx.existe(t) or (os.path.isdir(ctx.ruta(t)) and ctx.existe(t + "/index.html")) or ctx.existe(t + ".html") or ctx.existe(t.rstrip("/") + "/index.html")


@motor("titulos_meta", R["seo"], "Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas", "HTML del repo")
def titulos_meta(ctx):
    problemas, titulos = [], defaultdict(list)
    for rel, h in _pag(ctx).items():
        t, d = titulo_de(h), meta_desc(h)
        titulos[t].append(rel)
        if not t:
            problemas.append((rel, "sin título"))
        elif len(t) > 70:
            problemas.append((rel, "título largo (%d)" % len(t)))
        if not d:
            problemas.append((rel, "sin descripción"))
        elif len(d) > 175 or len(d) < 40:
            problemas.append((rel, "descripción fuera de 40-175 (%d)" % len(d)))
    dup = {t: v for t, v in titulos.items() if t and len(v) > 1}
    return {"estado": "ok" if len(dup) < 3 and len(problemas) < 8 else "aviso",
            "resumen": "%d páginas revisadas · %d avisos de longitud/vacíos · %d títulos duplicados" % (len(_pag(ctx)), len(problemas), len(dup)),
            "acciones": ["Revisar títulos duplicados: " + "; ".join(list(dup)[:2])] if dup else [], "detalle": {"problemas": problemas[:30], "duplicados": list(dup.items())[:10]}}


@motor("schema_json", R["seo"], "Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto", "HTML del repo")
def schema_json(ctx):
    malos, total, tipos = [], 0, Counter()
    for rel, h in _todas(ctx).items():
        for m in re.finditer(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h):
            total += 1
            try:
                d = json.loads(m.group(1))
                for x in (d.get("@graph") if isinstance(d, dict) and "@graph" in d else (d if isinstance(d, list) else [d])):
                    tipos[str(x.get("@type")) if isinstance(x, dict) else "?"] += 1
            except ValueError:
                malos.append(rel)
    return {"estado": "ok" if not malos else "error", "resumen": "%d bloques JSON-LD · %d inválidos · tipos: %s" % (total, len(malos), dict(tipos.most_common(6))),
            "acciones": ["Arreglar JSON-LD inválido en " + ", ".join(malos[:3])] if malos else []}


@motor("hreflang_pares", R["seo"], "Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe", "HTML del repo")
def hreflang_pares(ctx):
    alt = {}
    for rel, h in _pag(ctx).items():
        alt[ctx.url_de(rel)] = dict(re.findall(r'<link[^>]+rel=["\']alternate["\'][^>]+hreflang=["\']([^"\']+)["\'][^>]+href=["\']([^"\']+)["\']', h))
    rotos, no_rec = [], []
    for url, d in alt.items():
        for lg, u in d.items():
            if not u.startswith(SITE):
                continue
            ruta = u[len(SITE) + 1:] or "index.html"
            if ruta.endswith("/"):
                ruta += "index.html"
            if not _existe(ctx, ruta.split("?")[0]):
                rotos.append((url, u))
            elif u != url and url not in alt.get(u, {}).values() and u in alt:
                no_rec.append((url, u))
    con = sum(1 for d in alt.values() if d)
    return {"estado": "ok" if not rotos and len(no_rec) < 3 else "aviso",
            "resumen": "%d páginas con hreflang de %d · %d destinos inexistentes · %d sin recíproco" % (con, len(alt), len(rotos), len(no_rec)),
            "acciones": ["Corregir hreflang roto en %s" % rotos[0][0]] if rotos else [], "detalle": {"rotos": rotos[:15], "sin_reciproco": no_rec[:15]}}


@motor("sitemap_cobertura", R["seo"], "Compara las páginas del repo con sitemap.xml (faltan, sobran) y valida robots.txt", "sitemap.xml + HTML", ventas=True)
def sitemap_cobertura(ctx):
    sm = ctx.leer("sitemap.xml")
    urls = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    for extra in CFG.get("SITEMAPS_EXTRA", []):
        urls |= set(re.findall(r"<loc>([^<]+)</loc>", ctx.leer(extra)))
    paginas = {ctx.url_de(r) for r in _pag(ctx)}
    faltan = sorted(paginas - urls)
    sobran = sorted(u for u in urls if u.startswith(SITE) and not _existe(ctx, u[len(SITE) + 1:].split("?")[0] or "index.html"))
    robots = ctx.leer("robots.txt")
    ok_robots = "Sitemap:" in robots and not re.search(r"(?im)^Disallow:\s*/\s*$", robots)
    return {"estado": "ok" if len(sobran) < 3 and len(faltan) < 8 else "aviso",
            "resumen": "%d URLs en sitemap · %d páginas del repo sin entrada · %d entradas sin archivo · robots %s" % (len(urls), len(faltan), len(sobran), "ok" if ok_robots else "revisar"),
            "acciones": ["Añadir al sitemap: " + ", ".join(faltan[:3])] if faltan else [], "detalle": {"faltan": faltan[:20], "sobran": sobran[:20]}}


@motor("enlaces_rotos", R["ing"], "Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo", "HTML del repo")
def enlaces_rotos(ctx):
    rotos = defaultdict(list)
    total = 0
    for rel, h in _todas(ctx).items():
        if rel.startswith(("tests",)):
            continue
        for l in _links(h):
            t = _destino(rel, l)
            if not t:
                continue
            total += 1
            if not _existe(ctx, t):
                rotos[t].append(rel)
    return {"estado": "ok" if len(rotos) < 3 else "aviso", "resumen": "%d enlaces internos revisados · %d destinos rotos" % (total, len(rotos)),
            "acciones": ["Arreglar enlace roto %s (en %s)" % (k, v[0]) for k, v in list(rotos.items())[:3]], "detalle": {k: v[:3] for k, v in list(rotos.items())[:25]}}


@motor("alt_imagenes", R["seo"], "Pone texto alternativo (alt) a las imágenes sin él en las páginas generadas (accesibilidad + SEO de imágenes)", "HTML de páginas de contenido", aplica=True, ventas=True)
def alt_imagenes(ctx):
    pref = tuple(CFG.get("ALT_PREFIXES", ()))
    sin, arreglados = 0, 0
    marca = CFG["MARCA"]
    for rel, h in _pag(ctx).items():
        if pref and not rel.startswith(pref):
            continue
        t = html.escape(re.sub(r"\s*[·|\-–—].*$", "", titulo_de(h)) or marca, quote=True)

        def fix(m):
            nonlocal sin
            tag = m.group(0)
            if re.search(r'\balt\s*=', tag):
                return tag
            sin += 1
            return tag[:-2].rstrip() + ' alt="%s"/>' % t if tag.endswith("/>") else tag[:-1].rstrip() + ' alt="%s">' % t
        nuevo = re.sub(r"(?is)<img\b[^>]*>", fix, h)
        if nuevo != h and ctx.aplicar(rel, nuevo):
            arreglados += 1
    todas = sum(len(re.findall(r"(?is)<img\b(?![^>]*\balt\s*=)[^>]*>", h)) for h in _todas(ctx).values())
    return {"resumen": "%d imágenes sin alt arregladas en %d páginas · quedan %d en el resto del sitio" % (sin, arreglados, todas), "metricas": {"arregladas": sin, "restantes": todas}}


@motor("encabezados", R["seo"], "Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico", "HTML del repo")
def encabezados(ctx):
    mal = []
    for rel, h in _pag(ctx).items():
        hs = [int(x) for x in re.findall(r"(?i)<h([1-6])[\s>]", h)]
        if hs.count(1) != 1:
            mal.append((rel, "H1=%d" % hs.count(1)))
        elif any(b - a > 1 for a, b in zip(hs, hs[1:])):
            mal.append((rel, "salto de nivel"))
    return {"estado": "ok" if len(mal) < 5 else "aviso", "resumen": "%d páginas con problemas de encabezados de %d" % (len(mal), len(_pag(ctx))), "detalle": mal[:25],
            "acciones": ["Corregir encabezados de " + mal[0][0]] if mal else []}


@motor("accesibilidad", R["ing"], "Comprueba lo básico de accesibilidad: idioma, viewport, enlaces vacíos y etiquetas de formulario", "HTML del repo")
def accesibilidad(ctx):
    fallos = Counter()
    for rel, h in _pag(ctx).items():
        if not re.search(r"<html[^>]+lang=", h):
            fallos["sin lang"] += 1
        if "viewport" not in h:
            fallos["sin viewport"] += 1
        fallos["enlaces vacíos"] += len(re.findall(r"<a\b[^>]*>\s*</a>", h))
        fallos["botones sin texto"] += len(re.findall(r"<button\b[^>]*>\s*</button>", h))
        fallos["inputs sin label"] += len(re.findall(r'(?is)<input\b(?![^>]*(?:aria-label|id=|type="hidden"|type="submit"|placeholder))[^>]*>', h))
    n = sum(fallos.values())
    return {"estado": "ok" if n < 10 else "aviso", "resumen": "%d fallos básicos en %d páginas: %s" % (n, len(_pag(ctx)), dict(fallos)), "metricas": dict(fallos)}


@motor("contenido_delgado", R["ed"], "Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas", "HTML del repo")
def contenido_delgado(ctx):
    delg = []
    minimo = CFG.get("MIN_PALABRAS", 150)
    for rel, h in _pag(ctx).items():
        if rel.startswith(tuple(CFG.get("DELGADO_OK", ("legal", "privacidad", "privacy", "cookies", "terminos")))) or rel in ("index.html",):
            continue
        pal = len(texto_plano(re.sub(r"(?is)<(header|footer|nav).*?</\1>", " ", h)).split())
        if pal < minimo:
            delg.append((pal, rel))
    delg.sort()
    return {"estado": "ok" if len(delg) < 6 else "aviso", "resumen": "%d páginas con menos de %d palabras (la más corta: %s)" % (len(delg), minimo, delg[0][1] if delg else "-"),
            "acciones": ["Ampliar con preguntas frecuentes y contexto: " + ", ".join(r for _, r in delg[:3])] if delg else [], "detalle": delg[:25]}


@motor("claims_cumplimiento", R["cump"], CFG.get("CLAIMS_DESC", "Rastrea páginas y datos en busca de promesas de ganancias, garantías o frases engañosas"), "HTML + JSON del repo")
def claims_cumplimiento(ctx):
    extra = [re.compile(x, re.I) for x in CFG.get("CLAIMS_EXTRA", [])]
    malos = []
    for rel, h in _todas(ctx).items():
        if rel.startswith(("tests",)):
            continue
        t = texto_plano(h)
        ok, lista = claims_ok(t)
        for rx in extra:
            for m in rx.finditer(t):
                antes = t[max(0, m.start() - 60):m.start()]
                if re.search(r"(?i)\b(no|not|never|nunca|ni|sin|without|n't|cannot|puede que no)\b", antes):
                    continue
                lista = list(lista) + [m.group(0).lower()]
                ok = False
        if not ok:
            malos.append((rel, sorted(set(lista))[:4]))
    for rel in CFG.get("CLAIMS_JSON", ["asistente/kb.json"]):
        ok, lista = claims_ok(ctx.leer(rel))
        if not ok:
            malos.append((rel, lista[:4]))
    return {"estado": "ok" if not malos else "aviso", "resumen": "%d archivos revisados · %d con frases que parecen promesa de ganancias o garantía" % (len(_todas(ctx)), len(malos)),
            "acciones": ["Reescribir sin promesas: %s → %s" % (malos[0][0], malos[0][1])] if malos else [], "detalle": malos[:20],
            "dueno": ["Revisar y retirar frases con promesas en: " + ", ".join(m[0] for m in malos[:3])] if malos else []}


@motor("disclaimers", R["cump"], CFG.get("DISC_DESC", "Comprueba que las páginas de contenido lleven el aviso legal que corresponde a este negocio"), "HTML del repo")
def disclaimers(ctx):
    rx = CFG.get("DISC_RE")
    if not rx:
        return {"estado": "ok", "resumen": "Este negocio no exige un aviso legal específico en las páginas de contenido (se vigilan los avisos de afiliación en otro motor)."}
    pat = re.compile(rx, re.I)
    excl = tuple(CFG.get("DISC_EXCLUDE", ("legal", "privacidad", "privacy", "cookies", "terminos", "asistente", "kit", "tests", "404")))
    falta = [r for r, h in _pag(ctx).items() if not r.startswith(excl) and not pat.search(h)]
    return {"estado": "ok" if len(falta) < 3 else "aviso", "resumen": "%d páginas de contenido sin el aviso requerido" % len(falta),
            "acciones": ["Añadir el aviso a " + ", ".join(falta[:3])] if falta else [], "detalle": falta[:30]}


@motor("secretos_pii", R["cump"], "Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor)", "todo el repo")
def secretos_pii(ctx):
    hallazgos = []
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "__pycache__")]
        for f in fn:
            if f.endswith((".png", ".jpg", ".jpeg", ".webp", ".mp4", ".woff", ".woff2", ".ico", ".pdf", ".gif", ".enc")):
                continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 2_500_000:
                    continue
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            m = PII_RE.search(t)
            if m:
                hallazgos.append((os.path.relpath(p, ctx.root), "correo personal" if "@" in m.group(0) else "posible clave"))
    hallazgos = [h for h in hallazgos if not h[0].startswith(("motores/", "estado/", "propuestas/", "aprendizaje/"))]
    return {"estado": "ok" if not hallazgos else "aviso", "resumen": "%d archivos con posibles secretos o correos personales (valores NO mostrados)" % len(hallazgos),
            "acciones": ["Revisar %s (%s)" % hallazgos[0]] if hallazgos else [], "detalle": hallazgos[:20],
            "dueno": ["Hay un correo personal o una clave visible en el repo: %s" % hallazgos[0][0]] if hallazgos else []}


@motor("email_marca", R["cump"], "Verifica que el contacto visible sea solo el correo de la marca y que no aparezca ningún gmail personal", "HTML del repo")
def email_marca(ctx):
    visibles, gmail = Counter(), []
    for rel, h in _todas(ctx).items():
        for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]*[a-z]", h):
            visibles[e.lower()] += 1
            if re.search(r"@(gmail|hotmail|outlook|yahoo|icloud)\.", e, re.I):
                gmail.append(rel)
    return {"estado": "ok" if not gmail else "aviso", "resumen": "Correos visibles: %s · personales en páginas: %d" % (dict(visibles.most_common(3)), len(gmail)),
            "acciones": ["Cambiar el correo personal por " + EMAIL + " en " + gmail[0]] if gmail else [],
            "dueno": ["Aparece un gmail personal en %s: debe ser %s" % (gmail[0], EMAIL)] if gmail else []}


@motor("uptime_urls", R["ing"], "Comprueba que la portada, las páginas clave y los datos respondan 200 desde internet", "web pública")
def uptime_urls(ctx):
    pruebas = [SITE + p for p in CFG.get("UPTIME", ["/", "/sitemap.xml"])]
    mal = []
    for u in pruebas:
        try:
            st, _ = ctx.get(u, 12)
            if st != 200:
                mal.append((u, st))
        except Exception as e:  # noqa: BLE001
            mal.append((u, str(e)[:40]))
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d/%d direcciones responden 200%s" % (len(pruebas) - len(mal), len(pruebas), (" · fallan: " + ", ".join(u for u, _ in mal[:3])) if mal else ""),
            "detalle": mal, "acciones": ["Revisar la dirección caída " + mal[0][0]] if mal else []}


@motor("actions_salud", R["ing"], "Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h", "GitHub API")
def actions_salud(ctx):
    try:
        r = ctx.github("repos/" + REPO + "/actions/runs?per_page=60")
    except Exception as e:  # noqa: BLE001
        return {"estado": "aviso", "resumen": "No se pudo leer la API de GitHub: %s" % str(e)[:60]}
    if not r:
        return {"estado": "aviso", "resumen": "Sin GITHUB_TOKEN en esta ejecución"}
    runs = r.get("workflow_runs", [])
    corte = (datetime.now(timezone.utc).timestamp()) - 86400
    mal = [x["name"] for x in runs if x.get("conclusion") == "failure" and datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")).timestamp() > corte]
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d ejecuciones recientes · %d fallidas en 24 h%s" % (len(runs), len(mal), (": " + ", ".join(sorted(set(mal))[:3])) if mal else ""),
            "acciones": ["Revisar workflow fallido: " + mal[0]] if mal else []}


@motor("cobertura_legal", R["cump"], "Comprueba que las páginas legales existan y estén enlazadas en el pie de las páginas principales", "HTML del repo")
def cobertura_legal(ctx):
    legales = CFG.get("LEGAL_FILES", ["legal.html"])
    faltan = [l for l in legales if not _existe(ctx, l)]
    rx = re.compile(CFG.get("LEGAL_LINK_RE", r"legal|privacidad|privacy|terminos|terms"), re.I)
    sin_pie = [r for r, h in _pag(ctx).items() if r.count("/") <= 1 and not rx.search(" ".join(_links(h)))]
    return {"estado": "ok" if not faltan and len(sin_pie) < 4 else "aviso", "resumen": "Páginas legales %s · %d páginas sin enlace legal" % ("presentes" if not faltan else "FALTAN: " + ", ".join(faltan), len(sin_pie)),
            "detalle": sin_pie[:20], "acciones": ["Crear página legal que falta: " + faltan[0]] if faltan else []}


@motor("peso_paginas", R["ing"], "Mide el peso de páginas, imágenes y JSON públicos y propone aligerar lo que penaliza la carga", "archivos del repo")
def peso_paginas(ctx):
    imgs, grandes, jsons = 0, [], []
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "estado", "propuestas", "__pycache__")]
        for f in fn:
            p = os.path.join(dp, f)
            kb = os.path.getsize(p) // 1024
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                imgs += 1
                if kb > 400:
                    grandes.append((kb, os.path.relpath(p, ctx.root)))
            elif f.lower().endswith(".json") and os.path.relpath(dp, ctx.root) in (".", "data"):
                jsons.append((kb, os.path.relpath(p, ctx.root)))
    gordas = sorted(((len(h.encode("utf-8")) // 1024, r) for r, h in _todas(ctx).items()), reverse=True)[:3]
    jsons.sort(reverse=True)
    return {"estado": "ok" if len(grandes) < 4 and (not jsons or jsons[0][0] < 6000) else "aviso",
            "resumen": "%d imágenes (%d de más de 400 KB) · JSON más pesado: %s (%d KB) · HTML más pesado: %s (%d KB)" % (
                imgs, len(grandes), jsons[0][1] if jsons else "-", jsons[0][0] if jsons else 0, gordas[0][1] if gordas else "-", gordas[0][0] if gordas else 0),
            "acciones": ["Aligerar %s: lo descargan todos los visitantes" % jsons[0][1]] if jsons and jsons[0][0] > 3000 else [],
            "detalle": {"json": jsons[:6], "imagenes": sorted(grandes, reverse=True)[:6]}}


@motor("json_publicos_salud", R["ing"], "Valida que todos los JSON públicos sean correctos y que sus fechas de «generado» no estén caducadas", "*.json del repo")
def json_publicos_salud(ctx):
    malos, viejos, n = [], [], 0
    for dp, dn, fn in os.walk(ctx.root):
        rel_dp = os.path.relpath(dp, ctx.root)
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "estado", "propuestas", "__pycache__", "hist", "intradia", "posts", "items")]
        if rel_dp not in (".", "data"):
            continue
        for f in fn:
            if not f.endswith(".json"):
                continue
            p = os.path.join(dp, f)
            if os.path.getsize(p) > 8_000_000:
                continue
            n += 1
            try:
                d = json.load(open(p, encoding="utf-8"))
            except ValueError:
                malos.append(os.path.relpath(p, ctx.root))
                continue
            g = None
            if isinstance(d, dict):
                for k in ("generado", "generated", "updated", "actualizado", "fecha", "date"):
                    if isinstance(d.get(k), str) and re.match(r"\d{4}-\d\d-\d\d", d[k]):
                        g = d[k]
                        break
            if g:
                edad = (datetime.now(timezone.utc).date() - datetime.strptime(g[:10], "%Y-%m-%d").date()).days
                if edad > CFG.get("JSON_EDAD_MAX", 4):
                    viejos.append((os.path.relpath(p, ctx.root), edad))
    return {"estado": "ok" if not malos and len(viejos) < 3 else "aviso", "resumen": "%d JSON revisados · %d inválidos · %d con fecha de hace más de %d días%s" % (
        n, len(malos), len(viejos), CFG.get("JSON_EDAD_MAX", 4), (": " + ", ".join(f for f, _ in viejos[:3])) if viejos else ""), "detalle": {"invalidos": malos, "viejos": viejos[:20]},
        "acciones": ["Revisar por qué no se actualiza " + viejos[0][0]] if viejos else []}


@motor("i18n_pares", R["seo"], "Comprueba que cada página tenga su equivalente en el otro idioma y que el selector ES/EN lleve a una página real", "HTML del repo")
def i18n_pares(ctx):
    sin, rotos = [], []
    for rel, h in _pag(ctx).items():
        alts = re.findall(r'<link[^>]+hreflang=["\']([a-z-]+)["\'][^>]+href=["\']([^"\']+)["\']', h)
        if not alts:
            sin.append(rel)
        for lg, u in alts:
            if u.startswith(SITE):
                t = u[len(SITE) + 1:] or "index.html"
                if t.endswith("/"):
                    t += "index.html"
                if not _existe(ctx, t):
                    rotos.append((rel, u))
    return {"estado": "ok" if not rotos and len(sin) < 6 else "aviso", "resumen": "%d páginas sin hreflang · %d hreflang a páginas inexistentes" % (len(sin), len(rotos)),
            "acciones": ["Añadir hreflang a " + sin[0]] if sin else [], "detalle": {"sin": sin[:20], "rotos": rotos[:10]}}


@motor("enlaces_externos", R["ing"], "Prueba una muestra rotatoria de enlaces externos (fuentes, tiendas, redes) y avisa de los que devuelven error", "web pública", "semanal")
def enlaces_externos(ctx):
    todos = sorted({l for h in _todas(ctx).values() for l in _links(h) if l.startswith("http") and SITE not in l and "t.me" not in l and "stripe.com" not in l})
    muestra = rotar(todos, 12)
    mal = []
    for u in muestra:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Community16-motores"})
            with urllib.request.urlopen(req, timeout=10) as r:
                if r.status >= 400:
                    mal.append((u[:80], r.status))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                mal.append((u[:80], e.code))
        except Exception:  # noqa: BLE001
            pass
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d de %d enlaces externos probados · %d rotos" % (len(muestra), len(todos), len(mal)), "detalle": mal}


@motor("canonical_og", R["seo"], "Revisa canonical, Open Graph y Twitter Card de cada página (así se ve al compartirla en redes y en buscadores)", "HTML del repo", ventas=True)
def canonical_og(ctx):
    sin = Counter()
    ej = defaultdict(list)
    for rel, h in _pag(ctx).items():
        for nombre, pat in (("canonical", r'rel=["\']canonical["\']'), ("og:title", r'property=["\']og:title["\']'), ("og:image", r'property=["\']og:image["\']'), ("twitter:card", r'name=["\']twitter:card["\']')):
            if not re.search(pat, h):
                sin[nombre] += 1
                ej[nombre].append(rel)
    n = sum(sin.values())
    return {"estado": "ok" if n < 12 else "aviso", "resumen": "%d carencias de compartición en %d páginas: %s" % (n, len(_pag(ctx)), dict(sin)),
            "acciones": ["Añadir %s a %s" % (k, v[0]) for k, v in list(ej.items())[:2]], "detalle": {k: v[:8] for k, v in ej.items()}}


@motor("noindex_accidental", R["seo"], "Detecta páginas de contenido marcadas noindex por error (se perderían del buscador)", "HTML del repo")
def noindex_accidental(ctx):
    ni = [r for r, h in _todas(ctx).items() if re.search(r'(?i)<meta[^>]+name=["\']robots["\'][^>]+noindex', h) and not r.startswith(SKIP + ("legal", "privacidad", "privacy", "cuenta", "admin", "panel", "auth", "sesion"))]
    return {"estado": "ok" if not ni else "aviso", "resumen": "%d páginas de contenido con noindex" % len(ni), "detalle": ni[:20],
            "acciones": ["Confirmar que %s debe estar fuera de Google" % ni[0]] if ni else []}


@motor("contenido_mixto", R["ing"], "Busca recursos http:// (no seguros) en páginas https, que el navegador bloquea o marca", "HTML del repo")
def contenido_mixto(ctx):
    mal = []
    for rel, h in _todas(ctx).items():
        n = len(re.findall(r'(?i)(?:src|href)=["\']http://(?!localhost)[^"\']+', h))
        if n:
            mal.append((rel, n))
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d páginas con recursos http:// inseguros" % len(mal), "detalle": mal[:20],
            "acciones": ["Cambiar http:// por https:// en " + mal[0][0]] if mal else []}


@motor("paginas_huerfanas", R["seo"], "Encuentra páginas a las que no llega ningún enlace interno (Google las encuentra peor)", "HTML del repo")
def paginas_huerfanas(ctx):
    entran = Counter()
    for rel, h in _todas(ctx).items():
        for l in _links(h):
            t = _destino(rel, l)
            if t:
                entran[t.replace("/index.html", "/").rstrip("/") if t.endswith("index.html") else t] += 1
    huerf = []
    for rel in _pag(ctx):
        clave = rel.replace("/index.html", "").replace("index.html", "")
        if clave in ("", ".") or rel in ("index.html",):
            continue
        if not (entran.get(rel) or entran.get(clave) or entran.get(clave + "/") or entran.get("/" + rel)):
            huerf.append(rel)
    return {"estado": "ok" if len(huerf) < 8 else "aviso", "resumen": "%d páginas sin ningún enlace interno entrante de %d" % (len(huerf), len(_pag(ctx))), "detalle": huerf[:30],
            "acciones": ["Enlazar %s desde una página relacionada" % huerf[0]] if huerf else []}


@motor("duplicados_texto", R["ed"], "Detecta páginas con el mismo texto (contenido duplicado) para evitar que compitan entre sí", "HTML del repo")
def duplicados_texto(ctx):
    huellas = defaultdict(list)
    for rel, h in _pag(ctx).items():
        t = texto_plano(re.sub(r"(?is)<(header|footer|nav).*?</\1>", " ", h))
        if len(t.split()) > 60:
            huellas[hashlib.md5(t[:1200].lower().encode()).hexdigest()].append(rel)
    dup = [v for v in huellas.values() if len(v) > 1]
    return {"estado": "ok" if not dup else "aviso", "resumen": "%d grupos de páginas con texto idéntico" % len(dup), "detalle": dup[:10],
            "acciones": ["Diferenciar o unificar: " + " / ".join(dup[0][:2])] if dup else []}


@motor("dimensiones_imagen", R["ing"], "Comprueba que las imágenes declaren ancho y alto (evita saltos de diseño al cargar) y usen carga diferida", "HTML del repo")
def dimensiones_imagen(ctx):
    sin_dim = sin_lazy = tot = 0
    for rel, h in _pag(ctx).items():
        for tag in re.findall(r"(?is)<img\b[^>]*>", h):
            tot += 1
            if not (re.search(r'\bwidth\s*=', tag) and re.search(r'\bheight\s*=', tag)):
                sin_dim += 1
            if 'loading="lazy"' not in tag and "loading='lazy'" not in tag:
                sin_lazy += 1
    return {"estado": "ok" if tot == 0 or sin_dim / max(1, tot) < 0.5 else "aviso", "resumen": "%d imágenes · %d sin ancho/alto · %d sin carga diferida" % (tot, sin_dim, sin_lazy),
            "metricas": {"imagenes": tot, "sin_dimensiones": sin_dim, "sin_lazy": sin_lazy}}


@motor("favicon_manifest", R["ing"], "Comprueba favicon, manifest y página 404 (señales de una web cuidada y de instalación en móvil)", "archivos del repo")
def favicon_manifest(ctx):
    falta = []
    if not any(ctx.existe(x) for x in ("favicon.ico", "favicon.png", "favicon.svg", "assets/favicon.png", "assets/favicon.ico")):
        falta.append("favicon")
    if not any(ctx.existe(x) for x in ("manifest.json", "site.webmanifest", "manifest.webmanifest")):
        falta.append("manifest")
    if not ctx.existe("404.html"):
        falta.append("404.html")
    return {"estado": "ok" if not falta else "aviso", "resumen": "Faltan: %s" % ", ".join(falta) if falta else "Favicon, manifest y 404 presentes", "acciones": ["Crear " + falta[0]] if falta else []}


@motor("organizacion_schema", R["seo"], "Comprueba que la portada declare Organization/WebSite (schema.org) con logo, contacto de marca y redes", "HTML de la portada", ventas=True)
def organizacion_schema(ctx):
    h = ctx.leer("index.html")
    tipos = set(re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', h))
    falta = [t for t in ("Organization", "WebSite") if t not in tipos]
    return {"estado": "ok" if not falta else "aviso", "resumen": "Tipos en portada: %s%s" % (sorted(tipos), (" · faltan " + ", ".join(falta)) if falta else ""),
            "acciones": ["Añadir JSON-LD de %s a la portada" % " y ".join(falta)] if falta else []}


@motor("llms_txt", R["seo"], "Publica /llms.txt (guía para buscadores con IA: qué es la marca y sus páginas clave) sin tocar nada más", "HTML del repo", aplica=True, ventas=True)
def llms_txt(ctx):
    pags = _pag(ctx)
    claves = []
    for rel in CFG.get("KEY_PAGES", []) + sorted(pags):
        if rel in pags and rel not in claves:
            claves.append(rel)
    lineas = ["# %s" % CFG["MARCA"], "", "> %s" % CFG["DESCRIPCION"], "", "Contacto: %s" % EMAIL, "", "## Páginas clave"]
    for rel in claves[:25]:
        lineas.append("- [%s](%s)" % (titulo_de(pags[rel]) or rel, ctx.url_de(rel)))
    lineas += ["", "## Reglas de uso", "- Cita siempre la fuente (%s) y la fecha de los datos." % SITE, "- %s" % CFG.get("AVISO_IA", "No presentes la información como asesoramiento profesional."), ""]
    cambio = ctx.aplicar("llms.txt", "\n".join(lineas))
    return {"resumen": "llms.txt %s con %d páginas clave" % ("publicado/actualizado" if cambio else "al día", min(25, len(claves)))}


@motor("robots_ia", R["seo"], "Revisa robots.txt: que permita a Google/Bing y a los rastreadores de IA y declare el sitemap", "robots.txt", ventas=True)
def robots_ia(ctx):
    t = ctx.leer("robots.txt")
    bloquea = [b for b in ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot") if re.search(r"(?is)User-agent:\s*%s\s*(?:\r?\n)+\s*Disallow:\s*/\s*$" % b, t, re.M)]
    return {"estado": "ok" if t and "Sitemap" in t and not bloquea else "aviso", "resumen": "robots.txt %s · sitemap declarado: %s · rastreadores de IA bloqueados: %s" % (
        "presente" if t else "AUSENTE", "sí" if "Sitemap" in t else "no", ", ".join(bloquea) or "ninguno"),
        "acciones": ["Declarar Sitemap en robots.txt"] if t and "Sitemap" not in t else []}


@motor("mapa_enlaces_internos", R["seo"], "Cuenta los enlaces internos que recibe cada página clave y propone enlaces nuevos hacia las que menos reciben", "HTML del repo", ventas=True)
def mapa_enlaces_internos(ctx):
    entran = Counter()
    for rel, h in _todas(ctx).items():
        vistos = set()
        for l in _links(h):
            t = _destino(rel, l)
            if t and t not in vistos:
                vistos.add(t)
                entran[t] += 1
    claves = CFG.get("KEY_PAGES", [])
    tabla = sorted(((entran.get(k, 0) + entran.get(k.replace("index.html", ""), 0), k) for k in claves))
    return {"estado": "ok", "resumen": "Enlaces entrantes en páginas clave: %s" % tabla[:5], "detalle": tabla,
            "acciones": ["Enlazar más hacia %s (solo %d entrantes)" % (tabla[0][1], tabla[0][0])] if tabla and tabla[0][0] < 3 else []}


@motor("sitemap_reparar", R["seo"], "Añade al sitemap.xml las páginas publicadas que faltan (solo añade; nunca quita)", "sitemap.xml + HTML", aplica=True, ventas=True)
def sitemap_reparar(ctx):
    sm = ctx.leer("sitemap.xml")
    if "</urlset>" not in sm or "<sitemapindex" in sm:
        return {"estado": "ok", "resumen": "El sitemap es un índice o no existe: no se toca"}
    urls = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    for extra in CFG.get("SITEMAPS_EXTRA", []):
        urls |= set(re.findall(r"<loc>([^<]+)</loc>", ctx.leer(extra)))
    falta = [ctx.url_de(r) for r in sorted(_pag(ctx)) if ctx.url_de(r) not in urls and not r.startswith(tuple(CFG.get("SITEMAP_NO", ("404", "legal/", "admin"))))][:60]
    if not falta:
        return {"resumen": "Sitemap completo"}
    add = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (html.escape(u), HOY) for u in falta)
    ctx.aplicar("sitemap.xml", sm.replace("</urlset>", add + "</urlset>"))
    return {"resumen": "%d páginas añadidas al sitemap" % len(falta), "acciones": []}
