# -*- coding: utf-8 -*-
"""SportEVLab - PUBLICACION DIARIA EN REDES CON VETO (Facebook e Instagram).

  python3 scripts/redes.py preparar   (cada manana, despues de los pronosticos)
  python3 scripts/redes.py publicar   (cada hora)

preparar: crea la imagen del dia con el logo (social/AAAA-MM-DD.png, 1080x1350) con los 3 favoritos mas claros,
          el acierto en directo y el aviso 21+, y el texto en ingles y espanol. Lo apunta en social/cola.json y manda
          al dueno una vista previa a su Telegram personal (bot Premium) con el boton «🚫 No publicar».
publicar: lo que lleve 2 horas en la cola sin veto se publica en la pagina de Facebook y en Instagram.
          Solo funciona cuando existen los secretos META_PAGE_TOKEN (llave de pagina que no caduca), META_PAGE_ID
          y META_IG_ID; mientras falten, la publicacion queda «lista» y no se hace nada.
El veto lo apunta scripts/premium.py (boton del bot) en la coleccion privada social_vetos de Firebase.
Nunca se inventa nada: todo sale de los mismos datos que la web."""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telegram as T  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOCIAL = os.path.join(RAIZ, "social")
COLA = os.path.join(SOCIAL, "cola.json")
WEB = "https://sportevlab.com/"
ADMIN = "community16jalda@gmail.com"
ESPERA_H = 2
AHORA = datetime.now(timezone.utc)
GRAPH = "https://graph.facebook.com/v21.0/"
DEP_EN = {"futbol": "Soccer", "tenis": "Tennis", "baloncesto": "Basketball", "hockey": "Hockey", "americano": "Football",
          "mma": "MMA", "beisbol": "Baseball", "voleibol": "Volleyball", "rugby": "Rugby", "esports": "Esports"}


def leer_cola():
    try:
        with open(COLA, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"publicaciones": []}


def guardar_cola(c):
    os.makedirs(SOCIAL, exist_ok=True)
    c["publicaciones"] = c["publicaciones"][-60:]
    with open(COLA, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


def us(d):
    if not d or d <= 1:
        return ""
    return "+%d" % round((d - 1) * 100) if d >= 2 else "-%d" % round(100 / (d - 1))


def favoritos(px, n=3):
    """Los n mas claros, como mucho uno por deporte para que haya variedad."""
    out, vistos = [], set()
    for x in sorted(px, key=lambda y: -y["prob"]):
        if x["dep"] in vistos:
            continue
        vistos.add(x["dep"])
        out.append(x)
        if len(out) == n:
            break
    return out


def acierto_total():
    rec = T.record()
    n = sum(v[1] for v in rec.values())
    a = sum(v[0] * v[1] for v in rec.values())
    return (a / n, n) if n else (None, 0)


def imagen(top, ac, ruta):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1080, 1350
    im = Image.new("RGB", (W, H), (11, 15, 23))
    d = ImageDraw.Draw(im)
    for i in range(H):   # fondo con un brillo verde arriba y dorado abajo
        g = int(18 * max(0, 1 - i / 500))
        o = int(16 * max(0, (i - 850) / 500))
        d.line([(0, i), (W, i)], fill=(11 + o, 15 + g + o // 2, 23))
    fuente = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    normal = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    F = lambda s, b=True: ImageFont.truetype(fuente if b else normal, s)  # noqa: E731
    logo = Image.open(os.path.join(RAIZ, "img", "favicon-512.png")).convert("RGBA").resize((120, 120))
    im.paste(logo, (70, 70), logo)
    d.text((215, 88), "SportEVLab", font=F(56), fill=(255, 255, 255))
    d.text((217, 156), "Sports predictions built on real data", font=F(28, False), fill=(139, 149, 167))
    d.text((70, 260), "TODAY'S TOP PICKS", font=F(64), fill=(34, 197, 94))
    d.text((72, 340), AHORA.strftime("%A, %B %d").upper() + "  ·  PRONÓSTICOS DE HOY", font=F(28), fill=(233, 185, 73))
    def ajusta(texto, tam, ancho, negrita=True):
        """Reduce la letra hasta que el texto quepa (y si aun asi no cabe, lo corta con «…»)."""
        while tam > 20 and d.textlength(texto, font=F(tam, negrita)) > ancho:
            tam -= 2
        f = F(tam, negrita)
        while d.textlength(texto, font=f) > ancho and len(texto) > 4:
            texto = texto[:-2].rstrip() + "…"
        return texto, f

    y = 410
    for x in top:
        d.rounded_rectangle([60, y, W - 60, y + 200], radius=28, fill=(18, 24, 38), outline=(31, 41, 55), width=3)
        t, f = ajusta("%s · %s" % (DEP_EN.get(x["dep"], x["dep"]), x["comp"]), 28, 620, False)
        d.text((95, y + 22), t, font=f, fill=(139, 149, 167))
        t, f = ajusta("%s vs %s" % (x["a"], x["b"]), 34, 890)
        d.text((95, y + 62), t, font=f, fill=(229, 231, 235))
        t, f = ajusta("Pick: " + x["pick"], 40, 640)
        d.text((95, y + 122), t, font=f, fill=(255, 255, 255))
        d.text((W - 95, y + 145), "%d%%" % round(x["prob"] * 100), font=F(80), fill=(34, 197, 94), anchor="rm")
        y += 222
    if ac[0] is not None:
        t, f = ajusta("Live record: %.1f%% of %s settled picks · every hit and miss public" % (ac[0] * 100, "{:,}".format(ac[1])),
                      32, W - 140)
        d.text((W // 2, y + 30), t, font=f, fill=(229, 231, 235), anchor="mm")
    d.rounded_rectangle([60, H - 200, W - 60, H - 105], radius=24, fill=(233, 185, 73))
    t, f = ajusta("Free picks & Premium · sportevlab.com", 40, W - 180)
    d.text((W // 2, H - 152), t, font=f, fill=(26, 19, 0), anchor="mm")
    d.text((W // 2, H - 55), "21+ (18+ where permitted) · Not guarantees · 1-800-GAMBLER", font=F(26, False),
           fill=(139, 149, 167), anchor="mm")
    im.save(ruta, "PNG", optimize=True)


def gancho(dia):
    """Gancho que el motor de viralidad (c16_viralidad) recomienda hoy; queda apuntado para medir que funciona."""
    try:
        import c16_viralidad as V
        d = {"es": "-", "en": "-", "fecha": dia}
        V.aplicar(d, "picks", AHORA.toordinal(), False)
        if not d.get("gancho"):
            return "", "", None
        return d["en"].split("\n\n")[0], d["es"].split("\n\n")[0], d["gancho"]
    except Exception as ex:
        print("Redes: sin gancho de viralidad (%s)" % ex)
        return "", "", None


def textos(top, ac, n, g_en="", g_es=""):
    l_en = ([g_en] if g_en else []) + ["🎯 Today's clearest picks from our data model:"]
    l_es = ([g_es] if g_es else []) + ["🎯 Los pronósticos más claros de hoy según nuestro modelo:"]
    for x in top:
        c = (x.get("c") or {}).get("mejor", {}) if isinstance(x.get("c"), dict) else {}
        l_en.append("%s %s vs %s → %s (%d%%)" % (x["ic"], x["a"], x["b"], x["pick"], round(x["prob"] * 100)))
        l_es.append("%s %s vs %s → %s (%d %%)" % (x["ic"], x["a"], x["b"], T.pick(x["pick"], "es"), round(x["prob"] * 100)))
    if ac[0] is not None:
        l_en.append("📊 Live record: %.1f%% of %d settled picks. Every hit and miss is public." % (ac[0] * 100, ac[1]))
        l_es.append("📊 Acierto en directo: %.1f %% de %d pronósticos resueltos. Cada acierto y cada fallo es público."
                    % (ac[0] * 100, ac[1]))
    l_en.append("🆓 %d games analysed today. Free picks: %spicks/  ·  💎 Premium: every pick in your Telegram." % (n, WEB))
    l_es.append("🆓 %d partidos analizados hoy. Gratis: %spronosticos/  ·  💎 Premium: todos en tu Telegram." % (n, WEB))
    pie = ("🔞 21+ (18+ where permitted) · Probabilities, not guarantees · Gambling problem? 1-800-GAMBLER\n"
           "#sportspicks #NFLpicks #NBApicks #freepicks #sportsbetting #pronosticosdeportivos")
    return "\n".join(l_en) + "\n\n" + "\n".join(l_es) + "\n\n" + pie


def tg_premium(metodo, **params):
    tok = os.environ.get("TELEGRAM_PREMIUM_TOKEN", "").strip()
    datos = urllib.parse.urlencode({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in params.items()}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://api.telegram.org/bot%s/%s" % (tok, metodo), data=datos),
                                timeout=30) as r:
        return json.loads(r.read().decode())


def chat_dueno():
    """El Telegram personal del dueno (lo activa en Mi cuenta como cualquier usuario)."""
    if not os.environ.get("FIREBASE_CUENTA"):
        return None
    import firebase_admin
    from firebase_admin import credentials, firestore, auth
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(os.environ["FIREBASE_CUENTA"])))
    uid = auth.get_user_by_email(ADMIN).uid
    d = firestore.client().collection("telegram_privado").document(uid).get().to_dict() or {}
    return d.get("chat")


def preparar():
    cola = leer_cola()
    hoy = AHORA.strftime("%Y-%m-%d")
    if any(p["id"] == hoy for p in cola["publicaciones"]):
        print("Redes: la publicacion de hoy ya esta preparada.")
        return
    px = T.partidos(AHORA)
    top = favoritos(px)
    if len(top) < 2:
        print("Redes: hoy hay pocos partidos; no se prepara publicacion.")
        return
    ac = acierto_total()
    os.makedirs(SOCIAL, exist_ok=True)
    ruta = os.path.join(SOCIAL, hoy + ".png")
    imagen(top, ac, ruta)
    g_en, g_es, gid = gancho(hoy)
    texto = textos(top, ac, len(px), g_en, g_es)
    pub = {"id": hoy, "gancho": gid, "imagen": WEB + "social/" + hoy + ".png", "texto": texto, "estado": "pendiente",
           "creada": AHORA.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "publicar_desde": (AHORA + timedelta(hours=ESPERA_H)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    cola["publicaciones"].append(pub)
    guardar_cola(cola)
    print("Redes: publicacion del dia preparada (%s)" % ruta)
    try:
        chat = chat_dueno()
        if chat and os.environ.get("TELEGRAM_PREMIUM_TOKEN"):
            with open(ruta, "rb") as f:
                foto = f.read()
            aviso = ("📱 <b>SportEVLab · publicación de hoy</b> (Facebook e Instagram)\n"
                     "⏰ Si no pulsas «🚫 No publicar», sale sola en %d horas.\n\n%s" % (ESPERA_H, texto))[:1024]
            limite = "----sportevlab"
            cuerpo = []
            for k, v in (("chat_id", str(chat)), ("caption", aviso), ("parse_mode", "HTML"),
                         ("reply_markup", json.dumps({"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": "np:" + hoy}]]}))):
                cuerpo.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (limite, k, v)).encode())
            cuerpo.append(("--%s\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"hoy.png\"\r\nContent-Type: image/png\r\n\r\n"
                           % limite).encode() + foto + b"\r\n")
            cuerpo.append(("--%s--\r\n" % limite).encode())
            tok = os.environ["TELEGRAM_PREMIUM_TOKEN"].strip()
            req = urllib.request.Request("https://api.telegram.org/bot%s/sendPhoto" % tok, data=b"".join(cuerpo),
                                         headers={"Content-Type": "multipart/form-data; boundary=" + limite})
            urllib.request.urlopen(req, timeout=60).read()
            print("Redes: vista previa enviada al Telegram del dueno con el boton de veto.")
        else:
            print("Redes: el dueno aun no ha activado su Telegram personal; la vista previa se ve en social/cola.json.")
    except Exception as ex:
        print("Aviso Redes: no se pudo mandar la vista previa (%s)" % ex)


def vetadas():
    if not os.environ.get("FIREBASE_CUENTA"):
        return set()
    import firebase_admin
    from firebase_admin import credentials, firestore
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(os.environ["FIREBASE_CUENTA"])))
    return {d.id for d in firestore.client().collection("social_vetos").stream()}


def graph(ruta, **params):
    datos = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(urllib.request.Request(GRAPH + ruta, data=datos), timeout=60) as r:
        return json.loads(r.read().decode())


def publicar():
    cola = leer_cola()
    tok = os.environ.get("META_PAGE_TOKEN", "").strip()
    page, ig = os.environ.get("META_PAGE_ID", "").strip(), os.environ.get("META_IG_ID", "").strip()
    try:
        veto = vetadas()
    except Exception as ex:
        print("Redes: no se pudieron leer los vetos (%s); hoy no se publica nada por seguridad." % ex)
        return
    cambio = False
    for p in cola["publicaciones"]:
        if p["estado"] not in ("pendiente", "lista"):
            continue
        if p["id"] in veto:
            p["estado"] = "cancelada"
            cambio = True
            print("Redes: %s cancelada por el dueno." % p["id"])
            continue
        if datetime.strptime(p["publicar_desde"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) > AHORA:
            continue
        if AHORA - datetime.strptime(p["creada"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) > timedelta(hours=20):
            p["estado"] = "caducada"   # los pronosticos de ayer ya no sirven
            cambio = True
            continue
        if not (tok and page):
            if p["estado"] != "lista":
                p["estado"] = "lista"
                cambio = True
            print("Redes: %s lista; falta conectar Meta (META_PAGE_TOKEN y META_PAGE_ID)." % p["id"])
            continue
        hecho = p.setdefault("hecho", {})
        try:
            if "facebook" not in hecho:
                r = graph(page + "/photos", url=p["imagen"], caption=p["texto"], access_token=tok)
                hecho["facebook"] = r.get("post_id") or r.get("id")
            if ig and "instagram" not in hecho:
                c = graph(ig + "/media", image_url=p["imagen"], caption=p["texto"][:2200], access_token=tok)
                r = graph(ig + "/media_publish", creation_id=c["id"], access_token=tok)
                hecho["instagram"] = r.get("id")
            p["estado"] = "publicada"
            print("Redes: %s publicada (%s)." % (p["id"], ", ".join(hecho)))
        except Exception as ex:
            print("Aviso Redes: no se pudo publicar %s (%s); se reintenta en la proxima hora." % (p["id"], ex))
        cambio = True
    if cambio:
        guardar_cola(cola)


if __name__ == "__main__":
    (preparar if (sys.argv[1:] or ["publicar"])[0] == "preparar" else publicar)()
