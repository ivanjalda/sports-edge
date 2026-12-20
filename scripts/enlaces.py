# -*- coding: utf-8 -*-
"""SportEVLab - MOTOR DE ENLACES ROTOS (solo libreria estandar).

Recorre todas las paginas .html del repositorio (raiz, diario/, picks/, pronosticos/...), saca cada
enlace interno (href y src) y comprueba que el archivo al que apunta existe en el repositorio.
 - Ignora enlaces externos (otras webs), mailto:, tel:, javascript:, data: y los que solo son un "#ancla".
 - https://sportevlab.com/... cuenta como interno.
 - Las paginas con <base href="/"> resuelven los enlaces relativos desde la raiz de la web.
 - Un enlace a una carpeta vale si dentro hay un index.html. Se quitan ?consulta y #ancla.
Escribe data/enlaces.json. Termina siempre con codigo 0."""
import json
import os
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

DATA = "data"
SALIDA = os.path.join(DATA, "enlaces.json")
DOMINIOS = ("sportevlab.com", "www.sportevlab.com")
IGNORAR_CARPETAS = {".git", ".github", "node_modules", "__pycache__"}


class Lector(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.base = None
        self.enlaces = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "base" and a.get("href") is not None:
            self.base = a["href"]
        for k in ("href", "src"):
            if tag != "base" and a.get(k) is not None:
                self.enlaces.append(a[k].strip())


def paginas():
    out = []
    for raiz, carpetas, archivos in os.walk("."):
        carpetas[:] = [c for c in carpetas if c not in IGNORAR_CARPETAS]
        for f in archivos:
            if f.endswith(".html"):
                out.append(os.path.relpath(os.path.join(raiz, f), ".").replace(os.sep, "/"))
    return sorted(out)


def destino(pagina, base, enlace):
    """Ruta (desde la raiz del repo) a la que apunta el enlace, o None si no hay que comprobarlo."""
    if not enlace or enlace.startswith("#"):
        return None
    u = urlsplit(enlace)
    if u.scheme in ("mailto", "tel", "javascript", "data", "sms", "whatsapp", "blob"):
        return None
    if u.scheme in ("http", "https"):
        if (u.hostname or "").lower() not in DOMINIOS:
            return None
        ruta = u.path or "/"
    elif enlace.startswith("//"):
        if (u.hostname or "").lower() not in DOMINIOS:
            return None
        ruta = u.path or "/"
    elif u.scheme:
        return None
    else:
        ruta = u.path
        if not ruta:
            return None
        if not ruta.startswith("/"):
            if base is not None:
                b = urlsplit(base).path or "/"
                aqui = b if b.startswith("/") else "/" + os.path.dirname(pagina) + "/" + b
            else:
                aqui = "/" + os.path.dirname(pagina) + "/"
            if not aqui.endswith("/"):
                aqui = aqui.rsplit("/", 1)[0] + "/"
            ruta = aqui + ruta
    ruta = os.path.normpath(unquote(ruta)).replace(os.sep, "/").lstrip("/")
    return "" if ruta == "." else ruta


def existe(ruta):
    if ruta == "":
        return os.path.isfile("index.html")
    if os.path.isdir(ruta):
        return os.path.isfile(os.path.join(ruta, "index.html"))
    return os.path.isfile(ruta)


def main():
    pags = paginas()
    revisados, rotos = 0, []
    for pg in pags:
        try:
            with open(pg, encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except Exception:
            continue
        lector = Lector()
        try:
            lector.feed(txt)
        except Exception:
            pass
        vistos = set()
        for enlace in lector.enlaces:
            if enlace in vistos:
                continue
            vistos.add(enlace)
            ruta = destino(pg, lector.base, enlace)
            if ruta is None:
                continue
            revisados += 1
            if not existe(ruta):
                rotos.append({"pagina": pg, "enlace": enlace})
    informe = {"actualizado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
               "paginas": len(pags), "enlaces": revisados, "rotos": rotos}
    os.makedirs(DATA, exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(informe, f, ensure_ascii=False, indent=1)
    print("Enlaces de SportEVLab · %s" % informe["actualizado"])
    print("Paginas revisadas: %d · enlaces internos comprobados: %d · rotos: %d." % (len(pags), revisados, len(rotos)))
    for r in rotos[:50]:
        print("  ROTO en %s -> %s" % (r["pagina"], r["enlace"]))
    if len(rotos) > 50:
        print("  ... y %d mas (lista completa en %s)." % (len(rotos) - 50, SALIDA))
    return informe


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("Enlaces: no se pudo comprobar (%s)." % ex)
    sys.exit(0)
