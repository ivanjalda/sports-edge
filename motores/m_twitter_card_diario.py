# -*- coding: utf-8 -*-
"""SportEVLab · Tarjeta de Twitter/X declarada en la seccion diario (motor twitter_card_diario, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="twitter_card_diario", rol="Jefa de SEO", desc="Tarjeta de Twitter/X declarada en la seccion diario", fuente="HTML del sitio", freq="semanal")
def twitter_card_diario(ctx):
    SECCION = 'diario'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel, h in sorted(pags.items()) if not any(U.attr(t,"name").lower()=="twitter:card" for t in U.etiquetas(h,"meta"))]
    if malos:
        return U.resultado("aviso", "%d paginas sin twitter:card en %s" % (len(malos), SECCION),
                           ["Anadir <meta name=twitter:card content=summary_large_image>"], malos, n=len(malos))
    return U.resultado("ok", "twitter:card en todas las paginas de %s" % SECCION, n=0)
