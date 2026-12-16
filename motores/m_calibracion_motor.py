# -*- coding: utf-8 -*-
"""SportEVLab · Métricas de calibración del motor presentes (motor calibracion_motor, generado por la fábrica el 2026-12-16; solo este negocio)."""
import re
import json
import os
from base import motor, titulo_de, meta_desc
import util_fab as U
import perfil


@motor(id="calibracion_motor", rol="Analista de Datos", desc="Métricas de calibración del motor presentes", fuente="data/motor_futbol.json", freq="semanal")
def calibracion_motor(ctx):
    d = ctx.json("data/motor_futbol.json", None)
    if not isinstance(d, dict):
        return U.resultado("ok", "Aún no hay datos de calibración")
    motor = ((d.get("prueba") or {}).get("total") or {}).get("motor") or {}
    if not motor:
        return U.resultado("aviso", "Faltan métricas de calibración", ["Ejecutar el backtest para medir acierto/brier/logloss"])
    return U.resultado("ok", "Calibración presente (acierto %s, brier %s)" % (motor.get("acierto"), motor.get("brier")))
