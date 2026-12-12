# -*- coding: utf-8 -*-
"""SportEVLab - MOTOR DE CALIBRACION (solo libreria estandar).

Responde a una pregunta: cuando decimos "70 %", se cumple el 70 % de las veces?
Lee el historial real de predicciones ya resueltas (futbol, tenis y deportes de equipo), toma la
probabilidad del lado que elegimos (el favorito del modelo) y mira si acerto. Las agrupa en tramos
50-60, 60-70, 70-80, 80-90 y 90-100 %. Si en un tramo hay 30 predicciones o mas y el acierto real
se aleja mas de 8 puntos de la probabilidad media prometida, lo marca como "desviado".
No inventa nada: usa la misma logica que telegram.py (resultados) y el revisor.
Escribe data/calibracion.json. Termina siempre con codigo 0."""
import json
import os
import sys
from datetime import datetime, timezone

DATA = "data"
SALIDA = os.path.join(DATA, "calibracion.json")
TRAMOS = [(50, 60), (60, 70), (70, 80), (80, 90), (90, 100)]
MIN_N = 30          # predicciones minimas para poder marcar un tramo como desviado
MARGEN = 8.0        # puntos de diferencia a partir de los cuales se marca "desviado"

# mismos deportes y ligas que scripts/telegram.py
EQUIPOS = [("baloncesto", ["nba", "euroliga", "eurocup", "ncaab", "wnba"]),
           ("hockey", ["nhl", "ncaah"]),
           ("americano", ["nfl", "ncaaf"]),
           ("mma", ["ufc"]),
           ("beisbol", ["mlb"]),
           ("voleibol", ["voley"]),
           ("rugby", ["rug_6n", "rug_prem", "rug_top14", "rug_urc", "rug_cc", "rug_super"]),
           ("esports", ["lol"])]


def leer(nombre):
    try:
        with open(os.path.join(DATA, nombre), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def predicciones():
    """Lista de (deporte, probabilidad del lado elegido, acerto?) de todo lo ya resuelto."""
    out = []
    for p in leer("historial.json").get("predicciones", []):
        if p.get("resultado") in ("1", "X", "2"):
            pr = {"1": p.get("p_local"), "X": p.get("p_empate"), "2": p.get("p_visitante")}
            if None in pr.values():
                continue
            lado = max(pr, key=pr.get)
            out.append(("futbol", float(pr[lado]), lado == p["resultado"]))
    for q in leer("tenis_historial.json").get("predicciones", []):
        if q.get("resultado") in ("1", "2") and q.get("p1") is not None and q.get("p2") is not None:
            lado = "1" if q["p1"] >= q["p2"] else "2"
            out.append(("tenis", float(max(q["p1"], q["p2"])), lado == q["resultado"]))
    for dep, ligas in EQUIPOS:
        for clave in ligas:
            for r in leer("equipos_%s_historial.json" % clave).get("predicciones", []):
                if r.get("resultado") in ("L", "V") and r.get("pl") is not None and r.get("pv") is not None:
                    lado = "L" if r["pl"] >= r["pv"] else "V"
                    out.append((dep, float(max(r["pl"], r["pv"])), lado == r["resultado"]))
    return out


def tramos(lista):
    """Reparte (prob, acerto) en tramos y calcula media prometida y acierto real."""
    res = []
    for lo, hi in TRAMOS:
        sel = [(p, a) for _d, p, a in lista
               if lo <= p * 100 < hi or (hi == 100 and p * 100 >= 100)]
        n = len(sel)
        b = {"desde": lo, "hasta": hi, "n": n, "prometido": None, "real": None, "diferencia": None, "desviado": False}
        if n:
            prom = sum(p for p, _a in sel) / n
            real = sum(1 for _p, a in sel if a) / float(n)
            b["prometido"] = round(prom, 4)
            b["real"] = round(real, 4)
            b["diferencia"] = round((real - prom) * 100, 1)
            b["desviado"] = bool(n >= MIN_N and abs(real - prom) * 100 > MARGEN)
        res.append(b)
    return res


def main():
    todo = predicciones()
    en_tramos = [x for x in todo if x[1] * 100 >= 50]
    informe = {
        "actualizado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "criterio": {"min_n": MIN_N, "margen_puntos": MARGEN},
        "total": {"resueltas": len(todo), "en_tramos": len(en_tramos),
                  "bajo_50": len(todo) - len(en_tramos),
                  "aciertos": sum(1 for x in en_tramos if x[2])},
        "tramos": tramos(en_tramos),
        "dep": {},
    }
    for dep in sorted({x[0] for x in en_tramos}):
        sub = [x for x in en_tramos if x[0] == dep]
        informe["dep"][dep] = {"resueltas": len(sub), "aciertos": sum(1 for x in sub if x[2]),
                               "tramos": tramos(sub)}
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(informe, f, ensure_ascii=False, indent=1)

    print("Calibracion de SportEVLab · %s" % informe["actualizado"])
    print("Predicciones resueltas: %d (%d con favorito de 50 %% o mas, que son las que se agrupan)." %
          (len(todo), len(en_tramos)))
    for b in informe["tramos"]:
        if b["n"]:
            print("  %3d-%3d %%: %4d predicciones · prometido %.1f %% · real %.1f %%%s" %
                  (b["desde"], b["hasta"], b["n"], b["prometido"] * 100, b["real"] * 100,
                   "  <- DESVIADO" if b["desviado"] else ""))
        else:
            print("  %3d-%3d %%: sin predicciones" % (b["desde"], b["hasta"]))
    malos = [b for b in informe["tramos"] if b["desviado"]]
    print("Tramos desviados: %d." % len(malos) if malos else "Ningun tramo desviado: las probabilidades son honestas.")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:   # este motor nunca debe romper la ejecucion del motor principal
        print("Calibracion: no se pudo calcular (%s)." % ex)
    sys.exit(0)
