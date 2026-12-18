# -*- coding: utf-8 -*-
"""SportEVLab · Ancho completo (regla del dueno) en la seccion pronosticos (motor ancho_completo_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="ancho_completo_pronosticos", rol="Ingeniería Web", desc="Ancho completo (regla del dueno) en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def ancho_completo_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = [rel for rel, h in sorted(pags.items()) if re.search(r'(?i)max-width\s*:\s*\d{3,4}px', h or "")]
    if malos:
        return U.resultado("aviso", "%d paginas con ancho fijo en px en %s (regla: ocupar todo el ancho)" % (len(malos), SECCION),
                           ["Usar ancho fluido (%, vw o max-width:100%) para que ocupe toda la pantalla"], malos, n=len(malos))
    return U.resultado("ok", "Sin anchos fijos en px en %s" % SECCION, n=0)
