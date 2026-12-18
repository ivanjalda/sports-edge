# -*- coding: utf-8 -*-
"""SportEVLab · Páginas con poco contenido en la sección pronosticos (motor texto_pobre_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="texto_pobre_pronosticos", rol="Analista de Conversión", desc="Páginas con poco contenido en la sección pronosticos", fuente="HTML del sitio", freq="semanal")
def texto_pobre_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel, h in sorted(pags.items()) if len(U.texto(h).split()) < 120]
    if malos:
        return U.resultado("aviso", "%d páginas con poco texto en %s" % (len(malos), SECCION),
                           ["Ampliar el contenido útil (>120 palabras) para posicionar mejor"], malos, n=len(malos))
    return U.resultado("ok", "Contenido suficiente en %s" % SECCION, n=0)
