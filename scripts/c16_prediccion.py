# -*- coding: utf-8 -*-
"""ANALITICA PROPIA + PREDICCION SEMANAL.

1) Recoge (si hay almacen) los eventos anonimos de NUESTRA web que se guardaron con consentimiento y los suma por dia
   en data/analitica_diaria.json (visitas, registros, clics a Premium, pagos, abandonos, paginas mas vistas).
   Almacen: segun data/c16_config.json "almacen": "firestore" (usa el secreto FIREBASE_CUENTA que el repo ya tiene) o "ninguno" (seco).
2) Una vez por semana calcula la prevision de la semana siguiente SOLO con datos reales (minimo 14 dias) y manda un resumen
   corto a Telegram. Sin datos suficientes no inventa nada y no manda mensaje.
Uso: python scripts/c16_prediccion.py [--seco]   (--seco = no envia a Telegram)
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANA = os.path.join(RAIZ, "data", "analitica_diaria.json")
PRE = os.path.join(RAIZ, "data", "prediccion.json")
CFG = os.path.join(RAIZ, "data", "c16_config.json")
CAMPOS = ("visitas", "registros", "clics_premium", "pagos", "abandonos")
MIN_DIAS = 14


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


def agregar(eventos, dia):
    """Convierte la lista de eventos de un dia en una fila de resumen (funcion pura, se prueba sin red)."""
    fila = {"fecha": dia, "paginas": {}, "clics_por_origen": {}}
    for k in CAMPOS:
        fila[k] = 0
    for e in eventos:
        t = e.get("tipo")
        if t == "pagina":
            fila["visitas"] += 1
            p = str(e.get("pagina") or "/")[:80]
            fila["paginas"][p] = fila["paginas"].get(p, 0) + 1
        elif t == "registro":
            fila["registros"] += 1
        elif t == "clic_premium":
            fila["clics_premium"] += 1
        elif t == "pago":
            fila["pagos"] += 1
        elif t == "abandono":
            fila["abandonos"] += 1
        elif t == "clic_origen" and e.get("origen"):
            o = str(e["origen"])[:60]
            fila["clics_por_origen"][o] = fila["clics_por_origen"].get(o, 0) + 1
    fila["paginas"] = dict(sorted(fila["paginas"].items(), key=lambda x: -x[1])[:10])
    return fila


def recoger():
    cfg = _leer(CFG, {})
    if cfg.get("almacen") != "firestore" or not os.environ.get("FIREBASE_CUENTA"):
        print("Recogida en seco: no hay almacen configurado (almacen=%s)." % cfg.get("almacen"))
        return False
    import firebase_admin
    from firebase_admin import credentials, firestore
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(os.environ["FIREBASE_CUENTA"])))
    db = firestore.client()
    datos = _leer(ANA, [])
    hay = {d["fecha"] for d in datos}
    hoy = datetime.now(timezone.utc).date()
    for i in range(1, 15):
        d = (hoy - timedelta(days=i)).isoformat()
        if d in hay:
            continue
        docs = db.collection(cfg.get("coleccion", "analitica_eventos")).where("dia", "==", d).limit(5000).stream()
        ev = [x.to_dict() for x in docs]
        if ev:
            datos.append(agregar(ev, d))
    datos = sorted(datos, key=lambda x: x["fecha"])[-120:]
    _guardar(ANA, datos)
    print("Analitica: %d dias guardados" % len(datos))
    return True


def prevision(datos, hoy=None):
    """Prevision de la semana siguiente. Devuelve None si no hay al menos 14 dias reales."""
    datos = sorted(datos, key=lambda x: x["fecha"])
    if len(datos) < MIN_DIAS:
        return None
    ult = datos[-28:]
    sem = [ult[i:i + 7] for i in range(0, len(ult) - len(ult) % 7, 7)]
    if len(sem) < 2:
        sem = [ult[-14:-7], ult[-7:]]
    out = {}
    for k in CAMPOS:
        tot = [sum(int(d.get(k, 0)) for d in s) for s in sem]
        media = sum(tot) / len(tot)
        tend = tot[-1] - tot[-2]
        prev = max(0, round((media + tot[-1]) / 2 + tend / 2))
        out[k] = {"ultima_semana": tot[-1], "semana_anterior": tot[-2], "prevision": prev}
    paginas = {}
    for d in ult[-7:]:
        for p, v in (d.get("paginas") or {}).items():
            paginas[p] = paginas.get(p, 0) + int(v)
    out["mas_vistas"] = [p for p, _ in sorted(paginas.items(), key=lambda x: -x[1])[:3]]
    out["semanas_usadas"] = len(sem)
    return out


def mensaje(nombre, pr):
    def f(k, nom):
        v = pr[k]
        flecha = "sube" if v["ultima_semana"] > v["semana_anterior"] else ("baja" if v["ultima_semana"] < v["semana_anterior"] else "igual")
        return "• %s: %d la última semana (%s) → previsión %d" % (nom, v["ultima_semana"], flecha, v["prevision"])
    l = ["📈 %s · previsión de la semana que viene" % nombre,
         f("visitas", "Visitas"), f("registros", "Altas"), f("clics_premium", "Clics en Premium")]
    if pr["pagos"]["ultima_semana"] or pr["pagos"]["prevision"]:
        l.append(f("pagos", "Pagos"))
    if pr["mas_vistas"]:
        l.append("Lo más visto: " + ", ".join(pr["mas_vistas"]))
    l.append("Solo con datos reales de gente que aceptó las cookies. Es una estimación, no una promesa.")
    return "\n".join(l)


def telegram(texto):
    tok = (os.environ.get("TELEGRAM_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat = (os.environ.get("TELEGRAM_CHAT_ID") or os.environ.get("TELEGRAM_OWNER_ID") or "").strip()
    if not tok or not chat:
        print("Telegram: falta token o chat del dueño; mensaje no enviado.")
        return False
    try:
        req = urllib.request.Request("https://api.telegram.org/bot%s/sendMessage" % tok,
                                     data=json.dumps({"chat_id": chat, "text": texto}).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
        return True
    except Exception as ex:
        print("Telegram falló:", str(ex)[:80])
        return False


def main():
    seco = "--seco" in sys.argv
    try:
        recoger()
    except Exception as ex:
        print("Recogida no disponible:", str(ex)[:100])
    nombre = _leer(CFG, {}).get("negocio", "Negocio")
    datos = _leer(ANA, [])
    pr = prevision(datos)
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not pr:
        _guardar(PRE, {"fecha": hoy, "estado": "sin_datos_suficientes", "dias_con_datos": len(datos), "minimo": MIN_DIAS})
        print("Sin %d dias de datos reales (hay %d): no se predice nada ni se manda mensaje." % (MIN_DIAS, len(datos)))
        return
    _guardar(PRE, {"fecha": hoy, "estado": "ok", "prevision": pr})
    txt = mensaje(nombre, pr)
    print(txt)
    if not seco:
        telegram(txt)


if __name__ == "__main__":
    main()
