# -*- coding: utf-8 -*-
"""VETOS DE PUBLICACION GUARDADOS DE FORMA DURADERA (archivo data/vetos.json).

Problema que resuelve: el boton «🚫 No publicar» llega por Telegram (getUpdates). Si otro proceso del mismo bot
lee los mensajes con 'offset', Telegram los borra y el veto se perderia. Por eso cualquier script que lea
getUpdates debe llamar a guardar_vetos(lo_leido) ANTES de confirmar nada: asi el veto queda en el archivo.
Seguridad: si el archivo existe pero no se puede leer, leer_vetos() devuelve ok=False y NO se publica.
Solo usa la libreria estandar.
"""
import json
import os
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VETOS = os.path.join(RAIZ, "data", "vetos.json")
PREFIJO = "c16veto:"


def leer_vetos(ruta=None):
    """Devuelve (conjunto_de_ids, ok). ok=False si el archivo existe pero esta estropeado."""
    ruta = ruta or VETOS
    if not os.path.exists(ruta):
        return set(), True
    try:
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        ids = d.get("vetados") if isinstance(d, dict) else None
        if not isinstance(ids, list):
            return set(), False
        return set(str(i) for i in ids), True
    except Exception:
        return set(), False


def ids_de_updates(updates):
    """Ids de publicacion cuyo boton de veto aparece en una lista de updates de Telegram."""
    out = []
    for u in updates or []:
        try:
            d = ((u or {}).get("callback_query") or {}).get("data") or ""
        except Exception:
            continue
        if isinstance(d, str) and d.startswith(PREFIJO) and len(d) > len(PREFIJO):
            out.append(d[len(PREFIJO):])
    return out


def guardar_vetos(updates, ruta=None, escribir=True):
    """Guarda en el archivo los vetos vistos en 'updates'. Devuelve la lista de ids vetados que ha visto."""
    ruta = ruta or VETOS
    nuevos = ids_de_updates(updates)
    if not nuevos or not escribir:
        return nuevos
    actuales, ok = leer_vetos(ruta)
    if not ok:
        print("Vetos: data/vetos.json esta estropeado; no se toca (no se publicara nada hasta revisarlo).")
        return nuevos
    todos = sorted(actuales | set(nuevos))
    if set(todos) == actuales:
        return nuevos
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"vetados": todos, "actualizado": datetime.now(timezone.utc).isoformat()}, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ruta)
    return nuevos
