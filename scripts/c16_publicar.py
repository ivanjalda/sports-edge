# -*- coding: utf-8 -*-
"""PUBLICACION EN REDES CON AVISO A TELEGRAM Y VETO DE 2 HORAS.

Flujo (regla del dueño: sale sola salvo que pulse «No publicar»):
  preparar : toma publicaciones/ultima.json, la mete en data/cola_publicaciones.json y avisa por Telegram con el boton «🚫 No publicar».
  revisar  : (cada 30 min) lee si se pulso el boton; si pasaron 2 h sin veto y hay cuentas de Meta conectadas, publica en Facebook e Instagram.
Seguridad: si no puede leer Telegram NO publica (por si el veto no se pudo ver). Sin token de Meta no publica nada (queda «sin_cuentas»).
Secretos usados si existen: TELEGRAM_TOKEN o TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (chat privado del dueño), META_PAGE_TOKEN,
META_PAGE_ID, META_IG_USER_ID. Nunca se escriben claves en el codigo.
Uso: python scripts/c16_publicar.py preparar|revisar [--seco]
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLA = os.path.join(RAIZ, "data", "cola_publicaciones.json")
ULT = os.path.join(RAIZ, "publicaciones", "ultima.json")
CFG = os.path.join(RAIZ, "data", "c16_config.json")
VETO_HORAS = 2
GRAPH = "https://graph.facebook.com/v23.0"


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


def _tg(metodo, datos):
    tok = (os.environ.get("TELEGRAM_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not tok:
        return None
    try:
        req = urllib.request.Request("https://api.telegram.org/bot%s/%s" % (tok, metodo), data=json.dumps(datos).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8")).get("result")
    except Exception as ex:
        print("Telegram %s fallo: %s" % (metodo, str(ex)[:80]))
        return None


def _chat():
    return (os.environ.get("TELEGRAM_CHAT_ID") or os.environ.get("TELEGRAM_OWNER_ID") or "").strip()


def nueva_entrada(ult, ahora, cfg):
    idp = str(ult.get("id_viral") or ult.get("fecha") or ahora.strftime("%Y-%m-%d"))[:40]
    return {"id": idp, "creado": ahora.isoformat(), "publicar_a": (ahora + timedelta(hours=VETO_HORAS)).isoformat(),
            "estado": "pendiente", "es": ult.get("es", ""), "en": ult.get("en", ""),
            "imagen": ult.get("imagen_url") or "", "enlace": ult.get("enlace_en") or ult.get("enlace_es") or ""}


def aplicar_vetos(cola, updates):
    """Marca como vetadas las entradas cuyo boton se pulso. Devuelve los ids vetados ahora."""
    nuevos = []
    for u in updates or []:
        cb = u.get("callback_query") or {}
        d = cb.get("data", "")
        if d.startswith("c16veto:"):
            for e in cola:
                if e["id"] == d[8:] and e["estado"] in ("pendiente", "sin_cuentas"):
                    e["estado"] = "vetada"
                    nuevos.append(e["id"])
    return nuevos


def vencidas(cola, ahora):
    return [e for e in cola if e["estado"] == "pendiente" and datetime.fromisoformat(e["publicar_a"]) <= ahora]


def texto_post(e, cfg):
    partes = [e.get(l, "") for l in cfg.get("idiomas_redes", ["en", "es"]) if e.get(l)]
    return "\n\n".join(partes)[:2000]


def _post(url, params):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode("utf-8"))
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))


def publicar_meta(e, cfg):
    tok = os.environ.get("META_PAGE_TOKEN", "").strip()
    pagina = os.environ.get("META_PAGE_ID", "").strip() or str(cfg.get("meta", {}).get("page_id", ""))
    ig = os.environ.get("META_IG_USER_ID", "").strip() or str(cfg.get("meta", {}).get("ig_user_id", ""))
    if not tok or not (pagina or ig):
        return "sin_cuentas"
    txt, img = texto_post(e, cfg), e.get("imagen")
    ok = False
    try:
        if pagina and img:
            _post("%s/%s/photos" % (GRAPH, pagina), {"url": img, "caption": txt, "access_token": tok})
            ok = True
        if ig and img:
            c = _post("%s/%s/media" % (GRAPH, ig), {"image_url": img, "caption": txt, "access_token": tok})
            _post("%s/%s/media_publish" % (GRAPH, ig), {"creation_id": c["id"], "access_token": tok})
            ok = True
    except Exception as ex:
        print("Meta fallo:", str(ex)[:120])
        return "error" if not ok else "publicada"
    return "publicada" if ok else "sin_cuentas"


def preparar(seco):
    cfg = _leer(CFG, {})
    ult = _leer(ULT, {})
    if not ult.get("es") and not ult.get("en"):
        print("No hay publicacion preparada hoy.")
        return
    ahora = datetime.now(timezone.utc)
    cola = _leer(COLA, [])
    e = nueva_entrada(ult, ahora, cfg)
    if any(x["id"] == e["id"] for x in cola):
        print("Ya estaba en la cola:", e["id"])
        return
    cola.append(e)
    _guardar(COLA, cola[-60:])
    msg = ("🗓️ %s · publicación de hoy\n\n%s\n\nSe publicará sola en %d horas. Si no quieres que salga, pulsa el botón."
           % (cfg.get("negocio", ""), (e["es"] or e["en"])[:600], VETO_HORAS))
    if not seco and _chat():
        _tg("sendMessage", {"chat_id": _chat(), "text": msg,
                            "reply_markup": {"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": "c16veto:" + e["id"]}]]}})
    print("Preparada y en cola:", e["id"], "(aviso %s)" % ("enviado" if (not seco and _chat()) else "no enviado"))


def revisar(seco):
    cfg = _leer(CFG, {})
    cola = _leer(COLA, [])
    if not cola:
        print("Cola vacia.")
        return
    ahora = datetime.now(timezone.utc)
    ups = None
    if os.environ.get("C16_FAKE_UPDATES"):
        ups = json.loads(os.environ["C16_FAKE_UPDATES"])
    elif _chat() and not seco:
        # sin 'offset': leer no consume nada y no molesta a otros motores del mismo bot
        ups = _tg("getUpdates", {"allowed_updates": ["callback_query"], "timeout": 0})
    leido = ups is not None
    for i in aplicar_vetos(cola, ups):
        print("Vetada por el dueño:", i)
        if not seco:
            _tg("sendMessage", {"chat_id": _chat(), "text": "Hecho: la publicación %s no saldrá." % i})
    for e in vencidas(cola, ahora):
        if not leido:
            print("No se pudo leer Telegram: no se publica %s por seguridad (veto)." % e["id"])
            continue
        if seco:
            print("[seco] saldria:", e["id"])
            continue
        e["estado"] = publicar_meta(e, cfg)
        print("Publicacion %s -> %s" % (e["id"], e["estado"]))
        if e["estado"] == "publicada" and _chat():
            _tg("sendMessage", {"chat_id": _chat(), "text": "✅ Publicado en redes: %s" % e["id"]})
    _guardar(COLA, cola)


if __name__ == "__main__":
    acc = sys.argv[1] if len(sys.argv) > 1 else "revisar"
    seco = "--seco" in sys.argv
    (preparar if acc == "preparar" else revisar)(seco)
