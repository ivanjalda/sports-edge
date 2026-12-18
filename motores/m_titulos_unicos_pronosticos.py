# -*- coding: utf-8 -*-
"""SportEVLab · Titulos unicos dentro de la seccion pronosticos (motor titulos_unicos_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="titulos_unicos_pronosticos", rol="Jefa de SEO", desc="Titulos unicos dentro de la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def titulos_unicos_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    vistos = {}
    for rel, h in sorted(pags.items()):
        t = (titulo_de(h) or "").strip().lower()
        if t:
            vistos.setdefault(t, []).append(rel)
    dup = {t:v for t,v in vistos.items() if len(v) > 1}
    if dup:
        muestra = ["%s: %s" % (t[:30], ", ".join(v)) for t,v in list(dup.items())]
        return U.resultado("aviso", "%d titulos repetidos dentro de %s" % (len(dup), SECCION),
                           ["Dar a cada pagina un <title> unico"], muestra, n=len(dup))
    return U.resultado("ok", "Titulos unicos en %s" % SECCION, n=0)
