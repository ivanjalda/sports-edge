# -*- coding: utf-8 -*-
"""SportEVLab · Imágenes con texto alternativo en la sección pronosticos (motor img_alt_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="img_alt_pronosticos", rol="Ingeniería Web", desc="Imágenes con texto alternativo en la sección pronosticos", fuente="HTML del sitio", freq="semanal")
def img_alt_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        sin = [t for t in U.etiquetas(h, "img") if not U.attr(t, "alt")]
        if sin:
            malos.append("%s (%d sin alt)" % (rel, len(sin)))
    if malos:
        return U.resultado("aviso", "%d páginas con imágenes sin alt en %s" % (len(malos), SECCION),
                           ["Añadir un alt descriptivo a cada <img> (accesibilidad y SEO de imágenes)"], malos, n=len(malos))
    return U.resultado("ok", "Todas las imágenes con alt en %s" % SECCION, n=0)
