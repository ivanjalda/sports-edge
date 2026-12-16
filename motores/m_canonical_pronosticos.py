# -*- coding: utf-8 -*-
"""SportEVLab · Enlace canónico en la sección pronosticos (motor canonical_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="canonical_pronosticos", rol="Jefa de SEO", desc="Enlace canónico en la sección pronosticos", fuente="HTML del sitio", freq="semanal")
def canonical_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel, h in sorted(pags.items()) if not re.search(r'(?i)<link[^>]+rel=["\']canonical', h or "")]
    if malos:
        return U.resultado("aviso", "%d páginas sin enlace canónico en %s" % (len(malos), SECCION),
                           ["Añadir <link rel=canonical> con la URL preferida de la página"], malos, n=len(malos))
    return U.resultado("ok", "Canónico presente en %s" % SECCION, n=0)
