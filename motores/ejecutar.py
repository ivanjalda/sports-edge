# -*- coding: utf-8 -*-
"""Ejecuta TODOS los motores del negocio en una sola pasada diaria (hilos en paralelo, tiempos cortos).

Uso:  python motores/ejecutar.py [--todos] [--solo id1,id2] [--lista]
Escribe: estado/<motor>.json, propuestas/*.md, MOTORES.md, ROLES.md, INFORME_AL_DIRECTOR.md y los cambios en la web
que los motores aplican por su cuenta (solo páginas/datos seguros; precios, pagos, correos y redes pasan por aprobación).
"""
import importlib
import json
import os
import sys
import threading
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base  # noqa: E402
from base import Ctx, HOY, MOTORES, limpiar, toca_hoy  # noqa: E402
import perfil  # noqa: E402

for _m in perfil.MODULOS:
    importlib.import_module(_m)
perfil.ROL_DE.update({m['id']: m['rol'] for m in MOTORES})

LIMITE_TOTAL = int(base.env("MOTORES_LIMITE_SEG") or 240)  # tiempo máximo de toda la pasada
LIMITE_MOTOR = 90


def correr(ctx, m, res):
    t0 = time.time()
    try:
        r = m["fn"](ctx) or {}
        r.setdefault("estado", "ok")
    except Exception as e:  # noqa: BLE001
        r = {"estado": "error", "resumen": "Fallo del motor: %s" % limpiar(str(e))[:200],
             "detalle": limpiar(traceback.format_exc())[-600:]}
    r["segundos"] = round(time.time() - t0, 1)
    r["ventas"] = m["ventas"]
    r["rol"] = m["rol"]
    res[m["id"]] = r
    try:
        ctx.estado(m["id"], r)
    except Exception:  # noqa: BLE001
        pass


def tabla_motores(ctx, res):
    filas = ["| # | Motor | Rol | Qué hace | Datos | Frecuencia | Ventas | Estado |", "|---|---|---|---|---|---|---|---|"]
    n = 0
    for l in perfil.LEGACY:
        n += 1
        filas.append("| %d | %s | %s | %s | %s | %s | %s | %s |" % (n, l["id"], l["rol"], l["desc"], l["fuente"], l["freq"], "sí" if l.get("ventas") else "", l["estado"]))
    for m in MOTORES:
        n += 1
        r = res.get(m["id"]) or ctx.json("estado/%s.json" % m["id"], {}) or {}
        est = r.get("estado", "pendiente de primera ejecución")
        extra = (" · último: " + r["fecha"]) if r.get("fecha") else ""
        filas.append("| %d | %s | %s | %s | %s | %s | %s | %s%s |" % (
            n, m["id"], m["rol"], m["desc"], m["fuente"], m["freq"] + (" (IA)" if m["ia"] else ""),
            "sí" if m["ventas"] else "", est, extra))
    return n, "\n".join(filas)


def escribir_documentos(ctx, res, segundos, solo_hoy):
    n, tabla = tabla_motores(ctx, res)
    nuevos = len(MOTORES)
    ventas_n = sum(1 for m in MOTORES if m["ventas"])
    ventas_l = sum(1 for l in perfil.LEGACY if l.get("ventas"))
    cab = ("# MOTORES — %s\n\nEquipo **%s** (%s). Total: **%d motores reales** (%d existentes que ya funcionaban + %d nuevos). "
           "Motores nuevos de ventas/captación: %d de %d (%s). Todos trabajan solo dentro de este negocio.\n\n"
           "Los motores nuevos corren juntos en UNA pasada diaria (`motores/ejecutar.py`, workflow `motores.yml`, menos de 4 minutos); "
           "los semanales y mensuales rotan solos por día. Los existentes mantienen sus propios workflows.\n\n"
           "Reglas: nada de precios, pagos, Stripe, códigos de descuento, correos a clientes ni publicaciones públicas sin aprobación "
           "(quedan como PROPUESTA en `propuestas/` o pasan por el aviso de Telegram «🚫 No publicar»). Sin secretos ni datos personales en el repo.\n\n"
           % (self_marca(), perfil.EQUIPO, perfil.DIRECCION_TXT, n, len(perfil.LEGACY), nuevos, ventas_n, nuevos, "al menos la mitad: sí" if ventas_n * 2 >= nuevos else "MENOS DE LA MITAD"))
    ctx.aplicar("MOTORES.md", cab + tabla + "\n")
    # ROLES.md
    r = ["# ROLES — Equipo %s (%s)\n" % (perfil.EQUIPO, self_marca()), perfil.ROLES_INTRO, ""]
    for rol, d in perfil.ROLES.items():
        mots = [m["id"] for m in MOTORES if m["rol"] == rol] + [l["id"] for l in perfil.LEGACY if l["rol"] == rol]
        r.append("## %s\n%s\n- Obsesión: %s\n- KPIs: %s\n- Motores (%d): %s\n" % (rol, d["persona"], d["obsesion"], d["kpis"], len(mots), ", ".join(mots)))
    ctx.aplicar("ROLES.md", "\n".join(r))
    # INFORME_AL_DIRECTOR.md
    ok = [i for i, x in res.items() if x.get("estado") == "ok"]
    avisos = [(i, x) for i, x in res.items() if x.get("estado") == "aviso"]
    errores = [(i, x) for i, x in res.items() if x.get("estado") == "error"]
    L = ["# INFORME AL DIRECTOR — %s · %s" % (self_marca(), HOY),
         "", "Equipo **%s** → %s. Firmado: — %s, %s." % (perfil.EQUIPO, perfil.DIRECCION_TXT, perfil.EQUIPO_FIRMA, perfil.JEFE_EQUIPO), "",
         "## Resumen", "- Motores nuevos ejecutados hoy: %d de %d (ok %d · avisos %d · errores %d) en %.0f s." % (
             len(res), nuevos, len(ok), len(avisos), len(errores), segundos),
         "- Total del equipo: %d motores reales (%d existentes + %d nuevos)." % (n, len(perfil.LEGACY), nuevos),
         "- Cambios aplicados hoy en la web: %d · propuestas listas: %d." % (len(ctx.aplicados), len(ctx.propuestas)), "",
         "## Aprendizaje (últimas 30 ejecuciones)"]
    ap = ctx.json("estado/aprendizaje.json", {}) or {}
    ev = ctx.json("estado/evolucion.json", {}) or {}
    L.append("- %s" % (ap.get("resumen") or "Aún acumulando historial (hacen falta 5 ejecuciones por motor para puntuar)."))
    L.append("- %s" % (ev.get("resumen") or "Sin propuestas de evolución todavía."))
    L += ["", "## Ventas y captación de clientes"]
    for i, x in sorted(res.items()):
        if x.get("ventas") and x.get("resumen"):
            L.append("- **%s**: %s" % (i, x["resumen"]))
    L += ["", "## Top 5 acciones para la Dirección"]
    acc = []
    for i, x in sorted(res.items()):
        for a in (x.get("acciones") or [])[:2]:
            acc.append((0 if x.get("ventas") else 1, "%s: %s" % (i, a)))
    for _, a in sorted(acc, key=lambda z: z[0])[:5]:
        L.append("- " + a)
    L += ["", "## Aplicado hoy en la web (pasó los controles de calidad)"]
    L += ["- `%s`" % a for a in sorted(set(ctx.aplicados))[:40]] or ["- Nada nuevo hoy."]
    L += ["", "## Propuestas pendientes de aprobación (precios, correos, redes, marketplaces)"]
    L += ["- `%s`" % p for p in sorted(set(ctx.propuestas))[:40]] or ["- Ninguna nueva hoy."]
    L += ["", "## Alertas"]
    L += ["- %s (%s): %s" % (i, x.get("estado"), x.get("resumen", "")) for i, x in avisos + errores] or ["- Sin alertas."]
    L += ["", "## Necesita al dueño"]
    dueno = list(perfil.NECESITA_DUENO)
    for i, x in res.items():
        dueno += x.get("dueno") or []
    L += ["- " + d for d in dict.fromkeys(dueno)]
    L += ["", "— %s, %s" % (perfil.EQUIPO_FIRMA, perfil.JEFE_EQUIPO), ""]
    ctx.aplicar("INFORME_AL_DIRECTOR.md", "\n".join(L))
    ctx.aplicar("estado/_resumen.json", json.dumps({"fecha": HOY, "motores_hoy": len(res), "ok": len(ok), "avisos": len(avisos), "errores": len(errores),
                                                    "segundos": round(segundos, 1), "aplicados": sorted(set(ctx.aplicados)),
                                                    "propuestas": sorted(set(ctx.propuestas)), "ia": ctx.ia_proveedor}, ensure_ascii=False, indent=1) + "\n")


def self_marca():
    return perfil.MARCA


def main():
    args = sys.argv[1:]
    ctx = Ctx(perfil.PERFIL)
    if "--lista" in args:
        for m in MOTORES:
            print(m["id"], m["freq"], "ventas" if m["ventas"] else "")
        print(len(MOTORES), "motores nuevos")
        return
    solo = None
    for a in args:
        if a.startswith("--solo"):
            solo = (args[args.index(a) + 1] if a == "--solo" else a.split("=", 1)[1]).split(",")
    todos = "--todos" in args or base.env("MOTORES_TODOS") == "si"
    elegidos = []
    finales = []
    for m in MOTORES:
        if solo and m["id"] not in solo:
            continue
        if m.get("al_final"):
            finales.append(m)
            continue
        nunca = not ctx.existe("estado/%s.json" % m["id"])
        if solo or todos or nunca or toca_hoy(m):
            elegidos.append(m)
    res = {}
    t0 = time.time()
    cola = list(elegidos)
    lock = threading.Lock()

    def trabajador():
        while True:
            with lock:
                if not cola or time.time() - t0 > LIMITE_TOTAL:
                    return
                m = cola.pop(0)
            correr(ctx, m, res)

    hilos = [threading.Thread(target=trabajador, daemon=True) for _ in range(8)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join(max(1, LIMITE_TOTAL + LIMITE_MOTOR - (time.time() - t0)))
    ctx.res = res
    for m in finales:  # capa de aprendizaje: corre al final, con los resultados de hoy ya escritos
        correr(ctx, m, res)
    for m in cola:
        res.setdefault(m["id"], {"estado": "aviso", "resumen": "No dio tiempo hoy; sale en la próxima pasada.", "segundos": 0, "ventas": m["ventas"], "rol": m["rol"]})
    seg = time.time() - t0
    escribir_documentos(ctx, res, seg, len(elegidos) + len(finales))
    print("[motores] %s: %d motores en %.0f s · ok %d · avisos %d · errores %d · aplicados %d · propuestas %d · IA %s" % (
        perfil.MARCA, len(res), seg, sum(1 for x in res.values() if x["estado"] == "ok"), sum(1 for x in res.values() if x["estado"] == "aviso"),
        sum(1 for x in res.values() if x["estado"] == "error"), len(set(ctx.aplicados)), len(set(ctx.propuestas)), ctx.ia_proveedor))
    for i, x in sorted(res.items()):
        if x["estado"] == "error":
            print("  ERROR", i, x.get("resumen"))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
