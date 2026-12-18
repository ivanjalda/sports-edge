# -*- coding: utf-8 -*-
"""SportEVLab · Enlaces externos en nueva pestana seguros en la seccion pronosticos (motor enlace_externo_seguro_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="enlace_externo_seguro_pronosticos", rol="Ingeniería Web", desc="Enlaces externos en nueva pestana seguros en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def enlace_externo_seguro_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        for t in U.etiquetas(h, "a"):
            href = U.attr(t,"href")
            if U.es_externo(href) and "_blank" in U.attr(t,"target").lower() and "noopener" not in U.attr(t,"rel").lower():
                malos.append("%s -> %s" % (rel, href[:50]))
    if malos:
        return U.resultado("aviso", "%d enlaces externos en nueva pestana sin rel=noopener en %s" % (len(malos), SECCION),
                           ["Anadir rel=noopener a los enlaces con target=_blank (seguridad)"], malos, n=len(malos))
    return U.resultado("ok", "Enlaces externos seguros en %s" % SECCION, n=0)
