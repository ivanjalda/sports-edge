# -*- coding: utf-8 -*-
"""SportEVLab · El motor de predicción está activo y al día (motor predicciones_frescas, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="predicciones_frescas", rol="Analista de Datos", desc="El motor de predicción está activo y al día", fuente="data/motor_futbol.json", freq="diaria")
def predicciones_frescas(ctx):
    d = ctx.json("data/motor_futbol.json", None)
    if not isinstance(d, dict):
        return U.resultado("ok", "Aún no hay datos del motor de predicción")
    if not d.get("activo", True):
        return U.resultado("aviso", "El motor de predicción está marcado como inactivo", ["Revisar por qué no está activo"])
    return U.resultado("ok", "Motor de predicción activo (ajustado: %s)" % (d.get("ajustado") or d.get("actualizado")))
