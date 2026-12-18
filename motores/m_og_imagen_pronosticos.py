# -*- coding: utf-8 -*-
"""SportEVLab · Imagen social (og:image) declarada y real en la seccion pronosticos (motor og_imagen_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="og_imagen_pronosticos", rol="Jefa de SEO", desc="Imagen social (og:image) declarada y real en la seccion pronosticos", fuente="HTML del sitio", freq="semanal")
def og_imagen_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        img = ""
        for t in U.etiquetas(h, "meta"):
            if U.attr(t, "property").lower() == "og:image" or U.attr(t, "name").lower() == "og:image":
                img = U.attr(t, "content"); break
        if not img:
            malos.append(rel + " (sin og:image)")
        else:
            destino = U.rel_local(rel, img)
            if destino and not U.existe_repo(destino):
                malos.append(rel + " (og:image no existe)")
    if malos:
        return U.resultado("aviso", "%d paginas con og:image ausente o rota en %s" % (len(malos), SECCION),
                           ["Declarar og:image con una imagen real del repositorio"], malos, n=len(malos))
    return U.resultado("ok", "og:image correcto en %s" % SECCION, n=0)
