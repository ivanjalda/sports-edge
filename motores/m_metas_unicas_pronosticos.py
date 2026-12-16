# -*- coding: utf-8 -*-
"""SportEVLab · Meta descripciones unicas dentro de la seccion pronosticos (motor metas_unicas_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="metas_unicas_pronosticos", rol="Jefa de SEO", desc="Meta descripciones unicas dentro de la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def metas_unicas_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    vistos = {}
    for rel, h in sorted(pags.items()):
        d = (meta_desc(h) or "").strip().lower()
        if d:
            vistos.setdefault(d, []).append(rel)
    dup = {d:v for d,v in vistos.items() if len(v) > 1}
    if dup:
        muestra = [", ".join(v) for v in list(dup.values())]
        return U.resultado("aviso", "%d meta descripciones repetidas en %s" % (len(dup), SECCION),
                           ["Escribir una meta descripcion unica por pagina"], muestra, n=len(dup))
    return U.resultado("ok", "Meta descripciones unicas en %s" % SECCION, n=0)
