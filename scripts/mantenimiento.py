# -*- coding: utf-8 -*-
"""SportEVLab - MOTOR DE MANTENIMIENTO AUTOMATICO (solo libreria estandar).

Cada 2 horas busca fallos y arregla solo los que se pueden arreglar sin riesgo:
  1. Tareas de GitHub que fallaron (un corte de internet, una web de datos caida...): las vuelve a lanzar
     (como mucho 2 reintentos por tarea, para no entrar en bucle).
  2. Tareas que se han parado o llevan demasiado sin funcionar (motor, vigilante de Telegram, Premium):
     las arranca otra vez.
  3. Archivos de datos estropeados (que no se pueden leer): recupera la ultima version buena del historial
     del repositorio.
  4. Paginas de la web que no responden y errores de la revision diaria: los apunta como pendientes.
Deja el informe en data/mantenimiento.json, que se ve en "Mi cuenta -> Panel".
Nunca borra datos ni toca el historial publico de aciertos."""
import glob
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone, timedelta

REPO = os.environ.get("GITHUB_REPOSITORY", "ivanjalda/sports-edge")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
API = "https://api.github.com/repos/" + REPO
WEB = "https://sportevlab.com/"
INFORME = os.path.join("data", "mantenimiento.json")
AHORA = datetime.now(timezone.utc)
PRUEBA = os.environ.get("MANT_PRUEBA") == "1"   # solo mira, no cambia nada

# Tarea -> (archivo, horas maximas sin un turno bueno). None = no se arranca a mano.
VIGILAR = {
    "Motor": ("engine.yml", 16),
    "Resultados Telegram": ("resultados.yml", 2),
    "Premium": ("premium.yml", 4),
    "Mejora diaria": ("mejora.yml", 30),
}
NO_REINTENTAR = {"Revision diaria", "Mantenimiento"}   # su rojo es un aviso, no un corte
PAGINAS = ["", "directo.html", "futbol.html", "tenis.html", "equipos.html", "carreras.html", "estadisticas.html",
           "records.html", "aprender.html", "guia.html", "cuenta.html", "premium.html", "legal.html", "diario/",
           "nav.js", "sitemap.xml", "data/panel.json", "data/predicciones.json"]

arreglos, pendientes, comprobado = [], [], []


def gh(ruta, metodo="GET", datos=None):
    req = urllib.request.Request(API + ruta, method=metodo, data=json.dumps(datos).encode() if datos is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "sportevlab-mantenimiento"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cuerpo = r.read()
        return json.loads(cuerpo) if cuerpo else {}


def fecha(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if s else None


def horas(d):
    return (AHORA - d).total_seconds() / 3600.0 if d else 9999


# ------------------------------------------------------------------ 1 y 2. tareas de GitHub
def tareas():
    if not TOKEN:
        pendientes.append("Sin permiso para revisar las tareas de GitHub (falta GITHUB_TOKEN).")
        return
    runs = gh("/actions/runs?per_page=100").get("workflow_runs", [])
    por = {}
    for r in runs:
        por.setdefault(r["name"], []).append(r)
    for nombre, lista in sorted(por.items()):
        lista.sort(key=lambda r: r["created_at"], reverse=True)
        vivo = any(r["status"] in ("queued", "in_progress", "waiting", "pending", "requested") for r in lista)
        hechos = [r for r in lista if r["status"] == "completed"]
        if not hechos:
            continue
        ult = hechos[0]
        if ult["conclusion"] in ("failure", "timed_out") and nombre not in NO_REINTENTAR and not vivo:
            if horas(fecha(ult["created_at"])) < 24 and ult.get("run_attempt", 1) < 3:
                if not PRUEBA:
                    try:
                        gh("/actions/runs/%d/rerun-failed-jobs" % ult["id"], "POST", {})
                        arreglos.append("«%s» había fallado: relanzada sola (intento %d)." % (nombre, ult.get("run_attempt", 1) + 1))
                    except Exception as ex:
                        pendientes.append("«%s» falló y no se pudo relanzar: %s" % (nombre, ex))
                else:
                    arreglos.append("(prueba) «%s» se relanzaría." % nombre)
            else:
                pendientes.append("«%s» sigue fallando después de 2 reintentos. Mira el registro en GitHub." % nombre)
        else:
            comprobado.append("«%s»: %s" % (nombre, "en marcha" if vivo else "último turno correcto"))
    # tareas paradas o sin un turno bueno desde hace demasiado
    for nombre, (archivo, maxh) in VIGILAR.items():
        lista = por.get(nombre, [])
        vivo = any(r["status"] != "completed" for r in lista)
        buenos = [fecha(r["updated_at"]) for r in lista if r.get("conclusion") == "success"]
        ult_bueno = max(buenos) if buenos else None
        if vivo or (ult_bueno and horas(ult_bueno) <= maxh):
            continue
        if not lista and nombre == "Mejora diaria":
            continue  # aun no ha tenido su primer turno
        if PRUEBA:
            arreglos.append("(prueba) «%s» se arrancaría (sin turno bueno en %d h)." % (nombre, maxh))
            continue
        try:
            gh("/actions/workflows/%s/dispatches" % archivo, "POST", {"ref": "main"})
            arreglos.append("«%s» llevaba más de %d h sin funcionar: arrancada de nuevo." % (nombre, maxh))
        except Exception as ex:
            pendientes.append("«%s» está parada y no se pudo arrancar: %s" % (nombre, ex))


# ------------------------------------------------------------------ 3. archivos de datos
def git(*args):
    return subprocess.run(("git",) + args, capture_output=True, text=True).stdout


def datos():
    malos = 0
    total = 0
    for ruta in sorted(glob.glob("data/*.json")):
        total += 1
        try:
            with open(ruta, encoding="utf-8") as f:
                json.load(f)
            continue
        except Exception:
            malos += 1
        recuperado = False
        for h in git("log", "--format=%H", "-n", "40", "--", ruta).split():
            txt = git("show", "%s:%s" % (h, ruta))
            try:
                json.loads(txt)
            except Exception:
                continue
            if not PRUEBA:
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(txt)
            arreglos.append("%s estaba estropeado: recuperada la última versión buena (%s)." % (ruta, h[:7]))
            recuperado = True
            break
        if not recuperado:
            pendientes.append("%s está estropeado y no hay copia buena reciente." % ruta)
    comprobado.append("%d archivos de datos leídos (%d arreglados)" % (total, malos))


# ------------------------------------------------------------------ 4. web publicada y revision
def web():
    mal = 0
    for p in PAGINAS:
        try:
            req = urllib.request.Request(WEB + p, headers={"User-Agent": "sportevlab-mantenimiento"})
            with urllib.request.urlopen(req, timeout=25) as r:
                if r.status != 200:
                    raise Exception("respuesta %d" % r.status)
        except Exception as ex:
            if p == "diario/" and "404" in str(ex):
                continue  # se publica con la primera mejora diaria
            mal += 1
            pendientes.append("La página %s no responde (%s)." % (WEB + p, ex))
    comprobado.append("%d páginas de la web comprobadas (%d sin responder)" % (len(PAGINAS), mal))


def revision():
    try:
        rev = json.load(open("data/revision.json", encoding="utf-8"))
    except Exception:
        return
    for e in rev.get("errores") or []:
        pendientes.append("Revisión diaria: " + e)
    comprobado.append("Revisión diaria leída (%d errores, %d avisos)" % (len(rev.get("errores") or []), len(rev.get("avisos") or [])))


def main():
    for paso in (datos, tareas, web, revision):
        try:
            paso()
        except Exception as ex:
            pendientes.append("No se pudo completar «%s»: %s" % (paso.__name__, ex))
    try:
        inf = json.load(open(INFORME, encoding="utf-8"))
    except Exception:
        inf = {}
    hist = (inf.get("historial") or [])[-179:]
    hist.append({"fecha": AHORA.strftime("%Y-%m-%d %H:%M"), "arreglos": len(arreglos), "pendientes": len(pendientes)})
    total = sum(h["arreglos"] for h in hist if h["fecha"] >= (AHORA - timedelta(days=7)).strftime("%Y-%m-%d"))
    estado = "pendiente" if pendientes else ("arreglado" if arreglos else "ok")
    inf = {"fecha": AHORA.strftime("%Y-%m-%d %H:%M UTC"), "estado": estado, "arreglos": arreglos,
           "pendientes": pendientes, "comprobado": comprobado, "arreglos_7d": total, "historial": hist}
    for x in arreglos:
        print("ARREGLADO: " + x)
    for x in pendientes:
        print("PENDIENTE: " + x)
    for x in comprobado:
        print("OK: " + x)
    if not PRUEBA:
        with open(INFORME, "w", encoding="utf-8") as f:
            json.dump(inf, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
