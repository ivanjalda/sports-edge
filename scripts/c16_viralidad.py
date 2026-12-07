# -*- coding: utf-8 -*-
"""MOTOR DE VIRALIDAD (diario). Mide que publicaciones propias funcionan y deja que el publicador elija segun eso.

Fuentes (solo propias):
 1) Meta Graph API (insights de Instagram/Facebook) si hay token en los secretos: META_ACCESS_TOKEN o META_PAGE_TOKEN.
 2) Clics en nuestros enlaces (data/analitica_diaria.json, solo si la persona acepto las cookies).
 Si no hay ninguna, trabaja en seco: guarda lo publicado y NO inventa cifras.
Salida: data/viralidad.json. El publicador llama a elegir()/aplicar(). El veto "No publicar" no se toca.
Puntuacion = alcance + 5 x guardados + 10 x clics (misma regla siempre; se muestra en el JSON).
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(RAIZ, "data", "viralidad_registro.json")
SAL = os.path.join(RAIZ, "data", "viralidad.json")
CFG = os.path.join(RAIZ, "data", "c16_config.json")
ANA = os.path.join(RAIZ, "data", "analitica_diaria.json")
PESOS = {"alcance": 1, "guardados": 5, "clics": 10}
DIMS = ("gancho", "formato", "hora", "pregunta")
MIN_MEDIDAS = 7          # hasta tener 7 publicaciones medidas se explora por turnos
EXPLORAR_CADA = 5        # despues, 1 de cada 5 dias se prueba otra opcion


def _leer(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def _guardar(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def config():
    c = _leer(CFG, {})
    c.setdefault("ganchos", [])
    c.setdefault("formatos", ["imagen", "video"])
    c.setdefault("horas_utc", [14, 17, 20])
    return c


def puntuar(m):
    return sum(PESOS[k] * float(m.get(k) or 0) for k in PESOS)


def _media_meta(media_id, token):
    """Pide a Meta el alcance y guardados de una publicacion. Devuelve dict o None."""
    try:
        q = urllib.parse.urlencode({"metric": "reach,saved", "access_token": token})
        with urllib.request.urlopen("https://graph.facebook.com/v23.0/%s/insights?%s" % (media_id, q), timeout=30) as r:
            datos = json.loads(r.read().decode("utf-8")).get("data", [])
        out = {}
        for d in datos:
            v = (d.get("values") or [{}])[0].get("value")
            if d.get("name") == "reach":
                out["alcance"] = v
            if d.get("name") == "saved":
                out["guardados"] = v
        return out or None
    except Exception as ex:
        print("Meta insights no disponibles para", media_id, "-", str(ex)[:80])
        return None


def actualizar_metricas(reg):
    token = (os.environ.get("META_ACCESS_TOKEN") or os.environ.get("META_PAGE_TOKEN") or "").strip()
    ana = _leer(ANA, [])
    clics = {}
    for d in ana if isinstance(ana, list) else []:
        for k, v in (d.get("clics_por_origen") or {}).items():
            clics[k] = clics.get(k, 0) + int(v)
    fuentes = set()
    for e in reg:
        m = e.setdefault("metricas", {})
        if token and e.get("media_id"):
            r = _media_meta(e["media_id"], token)
            if r:
                m.update(r)
                fuentes.add("meta")
        if e.get("id") in clics:
            m["clics"] = clics[e["id"]]
            fuentes.add("clics_propios")
    return sorted(fuentes)


def _medidas(reg):
    return [e for e in reg if any((e.get("metricas") or {}).get(k) is not None for k in PESOS)]


def tabla(reg):
    med = _medidas(reg)
    gl = [puntuar(e["metricas"]) for e in med]
    media_global = sum(gl) / len(gl) if gl else 0.0
    res = {}
    for dim in DIMS:
        grupos = {}
        for e, p in zip(med, gl):
            if e.get(dim) is not None:
                grupos.setdefault(str(e[dim]), []).append(p)
        res[dim] = {}
        for k, v in grupos.items():
            n = len(v)
            # suavizado: con pocos datos se acerca a la media global (no se fia de 1 publicacion)
            res[dim][k] = {"n": n, "media": round(sum(v) / n, 1), "puntuacion": round((sum(v) + 2 * media_global) / (n + 2), 1)}
    return res, len(med)


def recomendar(opciones, dim, dia, tabla_, n_medidas):
    """Elige una opcion para hoy. Explora por turnos hasta tener datos; despues, la mejor (con 1 dia de cada 5 de prueba)."""
    opciones = [str(o) for o in opciones]
    if not opciones:
        return None
    turno = opciones[dia % len(opciones)]
    if n_medidas < MIN_MEDIDAS:
        return turno
    if dia % EXPLORAR_CADA == 0:
        return turno
    pun = tabla_.get(dim, {})
    cand = [(pun[o]["puntuacion"], o) for o in opciones if o in pun]
    return max(cand)[1] if cand else turno


def cargar():
    return _leer(SAL, {})


def elegir(opciones, dim, dia, defecto=None):
    """Para el publicador: devuelve la opcion que toca hoy segun lo que funciona."""
    try:
        s = cargar()
        return recomendar(opciones, dim, dia, s.get("puntuaciones", {}), int(s.get("publicaciones_medidas", 0))) or defecto
    except Exception:
        return defecto


def aplicar(datos, plan_id, dia, tiene_video, gancho_extra=None):
    """Para el publicador: anade el gancho elegido al texto de hoy y lo apunta en el registro. Devuelve archivos a guardar."""
    c = config()
    ganchos = {g["id"]: g for g in c["ganchos"]}
    gid = elegir(list(ganchos), "gancho", dia)
    hora = elegir(c["horas_utc"], "hora", dia, str(c["horas_utc"][0]))
    if gid:
        g = ganchos[gid]
        for lang in ("es", "en"):
            if g.get(lang) and datos.get(lang):
                datos[lang] = g[lang] + "\n\n" + datos[lang]
        datos["gancho"] = gid
        datos["pregunta"] = "si" if g.get("es", "").strip().startswith("¿") else "no"
    datos["formato"] = "video" if tiene_video else "imagen"
    datos["hora_utc"] = hora
    reg = _leer(REG, [])
    idp = "%s-%s" % (datos.get("fecha") or datetime.now(timezone.utc).strftime("%Y-%m-%d"), plan_id)
    datos["id_viral"] = idp
    reg = [e for e in reg if e.get("id") != idp]
    reg.append({"id": idp, "fecha": datos.get("fecha"), "plan": plan_id, "gancho": datos.get("gancho"),
                "formato": datos["formato"], "hora": hora, "pregunta": datos.get("pregunta"), "metricas": {}})
    _guardar(REG, reg[-200:])
    return ["data/viralidad_registro.json"]


def elegir_plan(rota, dia, defecto):
    """Elige el tema/plan del dia segun lo que mejor funciona (si el registro trae 'plan')."""
    try:
        s = cargar()
        return recomendar(rota, "plan", dia, s.get("puntuaciones", {}), int(s.get("publicaciones_medidas", 0))) or defecto
    except Exception:
        return defecto


def main():
    reg = _leer(REG, [])
    fuentes = actualizar_metricas(reg) if reg else []
    if reg:
        _guardar(REG, reg)
    pun, n = tabla(reg + [])
    # el plan tambien se puntua
    med = _medidas(reg)
    if med:
        gl = {}
        for e in med:
            gl.setdefault(str(e.get("plan")), []).append(puntuar(e["metricas"]))
        mg = sum(puntuar(e["metricas"]) for e in med) / len(med)
        pun["plan"] = {k: {"n": len(v), "media": round(sum(v) / len(v), 1), "puntuacion": round((sum(v) + 2 * mg) / (len(v) + 2), 1)} for k, v in gl.items()}
    c = config()
    dia = datetime.now(timezone.utc).timetuple().tm_yday
    sal = {
        "actualizado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "modo": "datos_reales" if n else "en_seco",
        "motivo_seco": "" if n else "Aun no hay alcance, guardados ni clics medidos (falta token de Meta o aceptaciones de cookies). No se inventa nada: se explora por turnos.",
        "fuentes": fuentes,
        "pesos": PESOS,
        "publicaciones_registradas": len(reg),
        "publicaciones_medidas": n,
        "puntuaciones": pun,
        "recomendacion_hoy": {
            "gancho": recomendar([g["id"] for g in c["ganchos"]], "gancho", dia, pun, n),
            "formato": recomendar(c["formatos"], "formato", dia, pun, n),
            "hora_utc": recomendar(c["horas_utc"], "hora", dia, pun, n),
        },
    }
    _guardar(SAL, sal)
    print("Viralidad: %s · %d registradas · %d medidas · hoy: %s" % (sal["modo"], len(reg), n, sal["recomendacion_hoy"]))


if __name__ == "__main__":
    main()
