# -*- coding: utf-8 -*-
"""SportEVLab · Atributo lang en <html> en la seccion pronosticos (motor html_lang_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="html_lang_pronosticos", rol="Ingeniería Web", desc="Atributo lang en <html> en la seccion pronosticos", fuente="HTML del sitio", freq="mensual")
def html_lang_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel,h in sorted(pags.items()) if not re.search(r'(?i)<html[^>]+\blang\s*=', h or "")]
    if malos:
        return U.resultado("aviso", "%d paginas sin atributo lang en <html> en %s" % (len(malos), SECCION),
                           ["Poner <html lang=es> o el idioma correcto de la pagina"], malos, n=len(malos))
    return U.resultado("ok", "Atributo lang presente en %s" % SECCION, n=0)
