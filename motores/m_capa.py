# -*- coding: utf-8 -*-
"""Capa de autoaprendizaje: motores `aprendizaje` y `evolucion` (corren al final de cada pasada, con los resultados de hoy ya escritos)."""
import importlib.util
import os
import sys

from base import motor
from perfil import R


def _cargar(nombre):
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aprendizaje")
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location("capa_" + nombre, os.path.join(d, nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@motor("aprendizaje", R["dat"], "Puntúa de 0 a 100 la utilidad de cada motor en sus últimas 30 ejecuciones (fiabilidad, productividad, eficiencia y valor de ventas)", "estado/*.json + API de Actions", al_final=True)
def aprendizaje(ctx):
    d = _cargar("aprendizaje").main()
    d = dict(d)
    d.pop("motor", None)
    d.pop("fecha", None)
    d.pop("firma", None)
    return d


@motor("evolucion", R["dat"], "Propone sustitutos para el 10 % peor y motores nuevos para los huecos (solo propone: nunca borra ni apaga nada)", "estado/aprendizaje.json", al_final=True)
def evolucion(ctx):
    _cargar("evolucion").main()
    d = dict(ctx.json("estado/evolucion.json", {}) or {})
    for k in ("motor", "fecha", "firma"):
        d.pop(k, None)
    d["acciones"] = ["Revisar propuestas/evolucion.md: %d sustituciones y %d motores nuevos" % (len(d.get("sustituciones", [])), len(d.get("huecos", [])))] if d.get("sustituciones") or d.get("huecos") else []
    return d
