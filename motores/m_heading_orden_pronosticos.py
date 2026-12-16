# -*- coding: utf-8 -*-
"""SportEVLab · Orden de encabezados sin saltos en la seccion pronosticos (motor heading_orden_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="heading_orden_pronosticos", rol="Jefa de SEO", desc="Orden de encabezados sin saltos en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def heading_orden_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        niveles = [int(x) for x in re.findall(r"(?is)<h([1-6])\b", h or "")]
        prev = 0; salta = False
        for n in niveles:
            if prev and n > prev + 1:
                salta = True; break
            prev = n
        if salta:
            malos.append(rel)
    if malos:
        return U.resultado("aviso", "%d paginas que saltan niveles de encabezado en %s" % (len(malos), SECCION),
                           ["No saltar de H1 a H3 sin H2 (orden de encabezados)"], malos, n=len(malos))
    return U.resultado("ok", "Orden de encabezados correcto en %s" % SECCION, n=0)
