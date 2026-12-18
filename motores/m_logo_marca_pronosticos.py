# -*- coding: utf-8 -*-
"""SportEVLab · Logo o nombre de marca visible en la seccion pronosticos (motor logo_marca_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="logo_marca_pronosticos", rol="Ingeniería Web", desc="Logo o nombre de marca visible en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def logo_marca_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    marca = (perfil.MARCA or "").lower()
    malos = []
    for rel, h in sorted(pags.items()):
        hl = (h or "").lower()
        if marca and marca not in hl and "logo" not in hl:
            malos.append(rel)
    if malos:
        return U.resultado("aviso", "%d paginas sin el nombre de marca ni logo en %s" % (len(malos), SECCION),
                           ["Mostrar el logo o el nombre de la marca en cada pagina (regla del dueno)"], malos, n=len(malos))
    return U.resultado("ok", "Marca o logo presente en %s" % SECCION, n=0)
