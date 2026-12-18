# -*- coding: utf-8 -*-
"""SportEVLab · Codificacion <meta charset> en la seccion pronosticos (motor meta_charset_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="meta_charset_pronosticos", rol="Ingeniería Web", desc="Codificacion <meta charset> en la seccion pronosticos", fuente="HTML del sitio", freq="mensual")
def meta_charset_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel,h in sorted(pags.items()) if not re.search(r'(?i)<meta[^>]+charset', h or "")]
    if malos:
        return U.resultado("aviso", "%d paginas sin <meta charset> en %s" % (len(malos), SECCION),
                           ["Declarar <meta charset=utf-8> al principio del <head>"], malos, n=len(malos))
    return U.resultado("ok", "charset declarado en %s" % SECCION, n=0)
