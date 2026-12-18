# -*- coding: utf-8 -*-
"""SportEVLab · Canonical absoluto (https) en la seccion pronosticos (motor canonical_absoluto_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="canonical_absoluto_pronosticos", rol="Jefa de SEO", desc="Canonical absoluto (https) en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def canonical_absoluto_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        can = ""
        for t in U.etiquetas(h, "link"):
            if "canonical" in U.attr(t,"rel").lower():
                can = U.attr(t,"href"); break
        if not can:
            malos.append(rel + " (sin canonical)")
        elif not can.startswith("https://"):
            malos.append(rel + " (canonical no absoluto)")
    if malos:
        return U.resultado("aviso", "%d paginas con canonical ausente o no absoluto en %s" % (len(malos), SECCION),
                           ["Declarar <link rel=canonical href=https://...> absoluto"], malos, n=len(malos))
    return U.resultado("ok", "Canonical absoluto en %s" % SECCION, n=0)
