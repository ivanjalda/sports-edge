# -*- coding: utf-8 -*-
"""SportEVLab · Imagenes internas que existen en la seccion pronosticos (motor img_src_existe_pronosticos, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="img_src_existe_pronosticos", rol="Ingeniería Web", desc="Imagenes internas que existen en la seccion pronosticos", fuente="HTML del sitio", freq="diaria")
def img_src_existe_pronosticos(ctx):
    SECCION = 'pronosticos'
    pags = U.paginas_de(ctx, SECCION)
    malos = []
    for rel, h in sorted(pags.items()):
        for t in U.etiquetas(h, "img"):
            src = U.attr(t, "src")
            if not src or src.startswith("data:") or U.es_externo(src):
                continue
            destino = U.rel_local(rel, src)
            if destino and not U.existe_repo(destino):
                malos.append("%s -> %s" % (rel, src))
    if malos:
        return U.resultado("aviso", "%d imagenes internas que no existen en %s" % (len(malos), SECCION),
                           ["Corregir la ruta o subir la imagen que falta"], malos, n=len(malos))
    return U.resultado("ok", "Todas las imagenes internas existen en %s" % SECCION, n=0)
