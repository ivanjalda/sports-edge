# -*- coding: utf-8 -*-
"""SportEVLab · Sin texto de relleno en la seccion picks (motor sin_placeholder_picks, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="sin_placeholder_picks", rol="Jefa de SEO", desc="Sin texto de relleno en la seccion picks", fuente="HTML del sitio", freq="semanal")
def sin_placeholder_picks(ctx):
    SECCION = 'picks'
    pags = U.paginas_de(ctx, SECCION)
    pat = re.compile(r"(?i)lorem ipsum|texto de ejemplo|placeholder|\bTODO\b|xxxxx")
    malos = [rel for rel,h in sorted(pags.items()) if pat.search(U.texto(h))]
    if malos:
        return U.resultado("aviso", "%d paginas con texto de relleno o pendiente en %s" % (len(malos), SECCION),
                           ["Sustituir el texto de relleno por contenido real"], malos, n=len(malos))
    return U.resultado("ok", "Sin texto de relleno en %s" % SECCION, n=0)
