/* Analitica propia con consentimiento (Community16). Sin datos personales, sin IP guardada, sin terceros de publicidad.
   - Aviso de cookies en el idioma de la pagina (ES o EN) con Aceptar / Rechazar (igual de faciles). Si rechaza, no se mide nada.
   - Si acepta: eventos anonimos de ESTA web: pagina, registro, clic_premium, pago, abandono, clic_origen.
   - Por defecto va EN SECO: no envia nada hasta que el dueno active window.C16_ANALITICA = { sink: "firestore" } (ver LEEME). */
(function () {
  "use strict";
  var CLAVE = "c16_cookies";
  var CFG = window.C16_ANALITICA || {};
  var es = /^es/i.test(document.documentElement.lang || navigator.language || "en");
  // Textos del aviso en el idioma de la pagina (antes salian ES+EN a la vez y en el movil tapaban los botones).
  var TX = {
    es: { t: "Usamos una medición anónima de esta web (páginas vistas y clics) para mejorarla. Sin datos personales y sin publicidad de terceros. Tú decides.", si: "Aceptar", no: "Rechazar", ck: "Cookies" },
    en: { t: "We use anonymous measurement of this site (page views and clicks) to improve it. No personal data and no third-party advertising. You decide.", si: "Accept", no: "Reject", ck: "Cookies" }
  };
  function esPagina() { return /^es/i.test(document.documentElement.lang || navigator.language || "en"); }
  var T = TX[es ? "es" : "en"];
  var ULT = {};
  function dia() { return new Date().toISOString().slice(0, 10); }
  function acepto() { try { return localStorage.getItem(CLAVE) === "si"; } catch (e) { return false; } }
  function enviar(ev) {
    if (!acepto()) return;
    var ahora = Date.now();
    if (ULT[ev.tipo] && ahora - ULT[ev.tipo] < 2000) return;
    ULT[ev.tipo] = ahora;
    ev.pagina = location.pathname.slice(0, 120);
    ev.lang = es ? "es" : "en";
    ev.dia = dia();
    try {
      if (CFG.sink === "firestore" && window.firebase && firebase.firestore) {
        firebase.firestore().collection(CFG.coleccion || "analitica_eventos").add(ev).catch(function () {});
      } else if (CFG.sink === "endpoint" && CFG.url && navigator.sendBeacon) {
        navigator.sendBeacon(CFG.url, JSON.stringify(ev));
      } else if (window.localStorage && localStorage.getItem("c16_debug")) {
        console.debug("[c16 en seco]", ev);
      }
    } catch (e) {}
  }
  function evento(tipo, extra) { var e = { tipo: tipo }; if (extra) { for (var k in extra) e[k] = extra[k]; } enviar(e); }
  function quitarAviso() { var b = document.getElementById("c16-aviso"); if (b) b.remove(); }
  function elegir(v) {
    try { localStorage.setItem(CLAVE, v); } catch (e) {}
    quitarAviso();
    if (v === "si") iniciar();
    boton();
  }
  function aviso() {
    quitarAviso();
    es = esPagina(); T = TX[es ? "es" : "en"];
    var b = document.createElement("div");
    b.id = "c16-aviso"; b.setAttribute("role", "dialog"); b.setAttribute("aria-label", T.ck);
    b.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#111;color:#fff;padding:14px 18px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:center;font:14px/1.4 system-ui,sans-serif;box-shadow:0 -2px 12px rgba(0,0,0,.4)";
    var p = document.createElement("span"); p.textContent = T.t; p.style.cssText = "flex:1 1 320px;max-width:900px";
    function bt(txt, v) {
      var x = document.createElement("button"); x.type = "button"; x.textContent = txt;
      x.style.cssText = "min-width:130px;padding:10px 18px;border-radius:8px;border:2px solid #fff;background:#fff;color:#111;font:600 14px system-ui,sans-serif;cursor:pointer";
      x.onclick = function () { elegir(v); }; return x;
    }
    b.appendChild(p); b.appendChild(bt(T.si, "si")); b.appendChild(bt(T.no, "no"));
    document.body.appendChild(b);
  }
  function boton() {
    if (document.getElementById("c16-ck")) return;
    var x = document.createElement("button"); x.id = "c16-ck"; x.type = "button"; x.textContent = T.ck;
    x.style.cssText = "position:fixed;left:8px;bottom:8px;z-index:99998;font:11px system-ui,sans-serif;padding:3px 8px;border-radius:6px;border:1px solid #888;background:rgba(255,255,255,.85);color:#333;cursor:pointer";
    x.onclick = aviso; document.body.appendChild(x);
  }
  function iniciar() {
    if (window.__c16_ini) return; window.__c16_ini = true;
    var q = location.search.match(/[?&]utm_content=([a-z0-9_-]{1,60})/i);
    evento("pagina");
    if (q) evento("clic_origen", { origen: q[1] });
    if (/gracias|thanks|success|pago-ok|pago_ok/i.test(location.pathname) || /[?&]pago=ok/.test(location.search)) evento("pago");
    var t0 = Date.now(), maxs = 0, fuera = false;
    window.addEventListener("scroll", function () {
      var h = document.documentElement.scrollHeight - innerHeight;
      if (h > 0) maxs = Math.max(maxs, scrollY / h);
    }, { passive: true });
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a,button"); if (!a) return;
      var h = (a.getAttribute("href") || "") + " " + (a.id || "") + " " + (a.className || "") + " " + (a.getAttribute("data-premium") || "");
      if (/stripe|premium|data-premium/i.test(h) || a.hasAttribute("data-premium")) evento("clic_premium");
    }, true);
    document.addEventListener("submit", function (e) {
      var f = e.target, s = ((f.id || "") + " " + (f.className || "") + " " + (f.getAttribute("action") || ""));
      if (/regist|signup|alta|join|unirse/i.test(s)) evento("registro");
    }, true);
    function salir() {
      if (fuera) return; fuera = true;
      if ((Date.now() - t0) < 15000 && maxs < 0.3) evento("abandono");
    }
    addEventListener("pagehide", salir);
  }
  window.c16 = { evento: evento, cookies: aviso };
  function arrancar() {
    var v = null; try { v = localStorage.getItem(CLAVE); } catch (e) {}
    if (v === "si") { iniciar(); boton(); } else if (v === "no") { boton(); } else { aviso(); }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arrancar); else arrancar();
})();
