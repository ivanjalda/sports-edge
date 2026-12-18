/* Casa de apuestas que se enseña: en la web en inglés (EE. UU.) solo se nombran casas con licencia en EE. UU.;
   las demás cuotas son de casas europeas y se dicen así, para no mandar a nadie de EE. UU. a una casa sin licencia allí */
(function(){
  var US=/^(draftkings|fanduel|betmgm|caesars|betrivers|espn ?bet|fanatics|hard ?rock|betparx|bally ?bet)/i;
  window.seCasa=function(casa,lang){
    if(!casa) return "";
    if(lang!=="en"||US.test(String(casa).trim())) return casa;
    return "a European sportsbook";
  };
})();
/* SportEVLab - piezas comunes a todas las paginas:
   cabecera con menu, modo dia/noche, ancho de pagina y columnas laterales de noticias.
   Cada pagina pone <header id="top"></header>, carga este archivo y llama a navRender(lang, "seccion")
   dentro de su render(). Los botones ES/EN llaman a setLang() de cada pagina. */
/* Estadisticas de visitas: Cloudflare Web Analytics (sin cookies, no sigue a nadie) */
(function(){
  try{
    if(location.hostname.indexOf("sportevlab.com")<0 || document.querySelector("script[data-cf-beacon]")) return;
    var b=document.createElement("script"); b.defer=true;
    b.src="https://static.cloudflareinsights.com/beacon.min.js";
    b.setAttribute("data-cf-beacon",'{"token": "153704af6eb349bd830a7e0f6535019e"}');
    document.head.appendChild(b);
  }catch(e){}
})();
(function(){
  var TX={
    es:{home:"Inicio",futbol:"Fútbol",tenis:"Tenis",baloncesto:"Baloncesto",hockey:"Hockey",americano:"Fútbol americano",mma:"MMA",beisbol:"Béisbol",voleibol:"Voleibol",rugby:"Rugby",esports:"Esports",motor:"Motor",golf:"Golf",directo:"En directo",stats:"Estadísticas",diario:"Diario",guia:"Guía",aprender:"Aprender",records:"Récords",entrar:"Entrar",micuenta:"Mi cuenta",dd:["🏠 Mi espacio","⭐ Mis favoritos","🔔 Mis avisos","⚙️ Ajustes","🚪 Cerrar sesión"],
        tk_live:"EN DIRECTO",tk_pick:"Pronóstico",tk_today:"Hoy llevamos %a de %n acertados",tk_wait:"Cargando marcadores y pronósticos…",
        ow_t:"Nuestras otras webs",ow_eq:"Análisis de acciones de bolsa y su valor intrínseco.",ow_nx:"Análisis y señales de trading en tiempo real.",ow_daz:"Ropa deportiva de calidad, marca registrada en EE. UU.",ow_val:"Academia de inversión: libros, guías y cursos.",ow_dzm:"Ropa y complementos de lujo a precio de saldo.",leg:["Privacidad","Cookies","Aviso legal","Juego responsable"],ow_go:"Visitar →",
        resp:"Solo para mayores de 18 años (21 en la mayoría de EE. UU.) · Las probabilidades son estimaciones estadísticas, no garantías · Juega con responsabilidad",
        news:"Noticias",newsof:"Noticias de",more:"Más noticias",ago_h:"hace %d h",ago_m:"hace %d min",tema:"Modo día / noche",picks:"⭐ Nuestros pronósticos",pick:"Pronóstico",odds:"Mejor cuota",at:"en",nopicks:"No hay pronósticos para las próximas horas.",allpicks:"Ver todos en Inicio →",today:"hoy",tomorrow:"mañana",draw:"Empate"},
    en:{home:"Home",futbol:"Football",tenis:"Tennis",baloncesto:"Basketball",hockey:"Hockey",americano:"American football",mma:"MMA",beisbol:"Baseball",voleibol:"Volleyball",rugby:"Rugby",esports:"Esports",motor:"Motorsport",golf:"Golf",directo:"Live",stats:"Statistics",diario:"Daily",guia:"Guide",aprender:"Learn",records:"Records",entrar:"Log in",micuenta:"My account",dd:["🏠 My space","⭐ My favourites","🔔 My alerts","⚙️ Settings","🚪 Log out"],
        tk_live:"LIVE",tk_pick:"Pick",tk_today:"Today: %a of %n correct",tk_wait:"Loading scores and picks…",
        ow_t:"Our other websites",ow_eq:"Stock analysis and intrinsic value.",ow_nx:"Real-time trading analysis and signals.",ow_daz:"Quality sportswear, US registered brand.",ow_val:"Investing academy: books, guides and courses.",ow_dzm:"Luxury clothing and accessories at outlet prices.",leg:["Privacy","Cookies","Legal notice","Responsible gambling"],ow_go:"Visit →",
        resp:"18+ only (21+ in most US states) · 1-800-GAMBLER · Probabilities are statistical estimates, not guarantees · Please gamble responsibly",
        news:"News",newsof:"News:",more:"More news",ago_h:"%dh ago",ago_m:"%d min ago",tema:"Light / dark mode",picks:"⭐ Our top picks",pick:"Pick",odds:"Best odds",at:"at",nopicks:"No picks for the next hours.",allpicks:"See all on Home →",today:"today",tomorrow:"tomorrow",draw:"Draw"}
  };
  var ITEMS=[
    ["home","index.html","🏠"],["directo","directo.html","🔴"],["futbol","futbol.html","⚽"],["tenis","tenis.html","🎾"],
    ["baloncesto","equipos.html?dep=baloncesto","🏀"],["hockey","equipos.html?dep=hockey","🏒"],["americano","equipos.html?dep=americano","🏈"],["mma","equipos.html?dep=mma","🥋"],["beisbol","equipos.html?dep=beisbol","⚾"],["voleibol","equipos.html?dep=voleibol","🏐"],["rugby","equipos.html?dep=rugby","🏉"],["esports","equipos.html?dep=esports","🎮"],["motor","carreras.html","🏁"],["golf","carreras.html?grupo=golf","⛳"],
    ["stats","estadisticas.html","📊"]
  ];
  var css=
    /* Modo dia: misma familia de colores que Equity Intelligence (gris claro, dorado y verde) */
    ":root[data-theme=light]{--bg:#f3f4f6;--card:#ffffff;--card2:#f7f7f5;--line:#e2e4e8;--txt:#1f2328;--mut:#5c6370;"+
      "--acc:#1e7a4c;--blue:#8a6a00;--red:#c0392b;--amb:#a15c00;--gold:#8a6a00}"+
    /* Modo dia: el dorado claro (#e9b949) no se lee sobre blanco; Premium y su precio en dorado oscuro */
    ":root[data-theme=light] #top .se-prem{color:#8a6a00!important}:root[data-theme=light] .oferta .tg{color:#8a6a00}"+
    ":root[data-theme=light] body{background:var(--bg);color:var(--txt)}"+
    ":root[data-theme=light] #top{background:#ffffff}"+
    ":root[data-theme=light] #top .se-logo{color:#111827}"+
    ":root[data-theme=light] #top nav a.on{border-bottom-color:#8a6a00}"+
    ":root[data-theme=light] #top .se-lang button.on{background:#8a6a00;border-color:#8a6a00;color:#fff}"+
    /* Cabecera */
    "#top{display:block;padding:0;border-bottom:1px solid var(--line);background:var(--bg);position:sticky;top:0;z-index:20}"+
    "#top .se-row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 28px 6px}"+
    "#top .se-logo{display:inline-flex;align-items:center;gap:10px;font-weight:800;font-size:22px;letter-spacing:-.3px;color:var(--txt);text-decoration:none}"+
    "#top .se-logo img{border-radius:8px}#top .se-logo b{color:#d4a52a;font-weight:800}"+
    "#top .se-logo span{color:var(--acc)}"+
    "#top .se-r{display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end}"+
    "#top .se-btn{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 12px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--txt);text-decoration:none;font-weight:700;font-size:13px;white-space:nowrap}"+
    "#top .se-btn:hover,#top .se-btn.on{border-color:var(--acc);color:var(--acc)}"+
    "#top .se-prem{border-color:rgba(233,185,73,.55)!important;color:#e9b949!important}#top .se-prem:hover,#top .se-prem.on{background:rgba(233,185,73,.14)!important}"+
    "#top .se-dd{position:relative}#top .se-ddm{display:none;position:absolute;right:0;top:38px;min-width:200px;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 30px rgba(0,0,0,.35);padding:6px;z-index:60}"+
    "#top .se-dd.abierto .se-ddm{display:block}#top .se-ddm a{display:block;padding:9px 12px;border-radius:8px;color:var(--txt);text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap}#top .se-ddm a:hover{background:var(--card2)}#top .se-ddm a.sal{border-top:1px solid var(--line);margin-top:4px;color:var(--mut)}"+
    "#top .se-acc{background:var(--acc);border-color:var(--acc);color:#04130a}#top .se-acc:hover,#top .se-acc.on{color:#04130a;filter:brightness(1.1)}"+
    "#top .se-th{background:var(--card);border:1px solid var(--line);color:var(--txt);height:32px;min-width:38px;border-radius:8px;cursor:pointer;font-size:16px;line-height:1}"+
    "#top .se-lang button{background:var(--card);color:var(--mut);border:1px solid var(--line);padding:6px 12px;cursor:pointer;font-weight:700;font-size:13px}"+
    "#top .se-lang button.on{color:var(--bg);background:var(--acc);border-color:var(--acc)}"+
    "#top nav{display:flex;gap:4px;flex-wrap:wrap;padding:0 22px}"+
    "#top nav a{color:var(--mut);text-decoration:none;font-weight:600;font-size:13.5px;padding:10px 8px;border-bottom:3px solid transparent;white-space:nowrap}"+
    "#top nav a:hover{color:var(--txt)}"+
    "#top nav a.on{color:var(--txt);border-bottom-color:var(--acc)}"+
    /* Filtros de ligas: todos visibles, sin barra de desplazamiento */
    ".chips,.ligas,.sports,.tabs{flex-wrap:wrap!important;overflow:visible!important}"+
    /* Ancho de pagina con columnas laterales */
    ".se-wrap{display:flex;gap:26px;padding:0 28px;align-items:flex-start}"+
    ".se-wrap>main{flex:1 1 auto;min-width:0;max-width:none!important;margin:0!important;padding-left:0!important;padding-right:0!important}"+
    ".se-side{flex:0 0 300px;width:300px;padding-top:22px;position:sticky;top:96px;max-height:calc(100vh - 110px);overflow-y:auto;scrollbar-width:thin}"+
    ".se-side h3{font-size:13px;text-transform:uppercase;letter-spacing:1px;color:var(--blue);margin:0 0 10px}"+
    ".se-n{display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-bottom:10px;text-decoration:none;color:var(--txt)}"+
    ".se-n:hover{border-color:var(--acc)}"+
    ".se-n img{display:block;width:100%;height:150px;object-fit:cover;background:var(--card2)}"+
    ".se-n .b{padding:9px 11px}"+
    ".se-n .s{font-size:11px;color:var(--mut);margin-bottom:3px}"+
    ".se-n .s b{color:var(--blue)}"+
    ".se-n .h{font-size:13.5px;line-height:1.35;font-weight:600}"+
    ".se-n.sm{display:grid;grid-template-columns:76px 1fr}"+
    ".se-n.sm img{height:100%;min-height:70px}"+
    ".se-n.sm .h{font-size:13px;font-weight:500}"+
    ".se-left{order:-1}"+
    "@media(min-width:1800px){.se-side{flex-basis:360px;width:360px}.se-n img{height:180px}}"+
    /* Columna izquierda: nuestros pronosticos destacados */
    ".se-pk{display:block;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:10px;padding:9px 11px;margin-bottom:9px;text-decoration:none;color:var(--txt)}"+
    ".se-pk:hover{border-color:var(--acc)}"+
    ".se-pk .se-ps{font-size:11px;color:var(--mut);margin-bottom:2px}"+
    ".se-pk .se-pm{font-size:13.5px;font-weight:600;line-height:1.3}"+
    ".se-pk .se-pp{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-top:5px;font-size:12.5px}"+
    ".se-pk .se-pp b{color:var(--acc);font-size:15px}"+
    ".se-pk .se-pc{font-size:11.5px;color:var(--mut);margin-top:2px}"+
    ".se-pk .se-pbar{height:5px;border-radius:3px;background:var(--line);margin-top:6px;overflow:hidden}"+
    ".se-pk .se-pbar i{display:block;height:100%;background:var(--acc)}"+
    ".se-side .se-empty{font-size:13px;color:var(--mut);border:1px dashed var(--line);border-radius:10px;padding:12px}"+
    "@media(max-width:1340px){.se-left{display:none}}"+
    "@media(max-width:1060px){.se-wrap{display:block}.se-side{position:static;width:auto;max-height:none;overflow:visible;padding-top:10px}"+
      ".se-side .se-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}.se-side .se-n{margin-bottom:0}}"+
    /* Barra en movimiento */
    ".se-tk{display:flex;align-items:center;overflow:hidden;background:var(--card2);border-bottom:1px solid var(--line);height:34px;font-size:13px;white-space:nowrap}"+
    ".se-tk .tk-lab{flex:0 0 auto;background:var(--red);color:#fff;font-weight:800;font-size:11px;letter-spacing:1px;padding:0 12px;height:100%;display:flex;align-items:center;z-index:1}"+
    ".se-tk .tk-vp{flex:1;overflow:hidden;position:relative;height:100%}"+
    ".se-tk .tk-tr{display:inline-flex;align-items:center;height:100%;gap:0;animation:setk var(--d,60s) linear infinite;will-change:transform}"+
    ".se-tk:hover .tk-tr{animation-play-state:paused}"+
    ".se-tk .tk-it{display:inline-flex;align-items:center;gap:6px;padding:0 18px;border-right:1px solid var(--line);color:var(--txt);text-decoration:none}"+
    ".se-tk .tk-it .tk-m{color:var(--mut)} .se-tk .tk-it b{font-weight:800} .se-tk .tk-it .tk-lv{color:var(--red);font-weight:700} .se-tk .tk-it .tk-g{color:var(--acc);font-weight:700}"+
    "@keyframes setk{from{transform:translateX(0)}to{transform:translateX(-50%)}}"+
    "@media(prefers-reduced-motion:reduce){.se-tk .tk-tr{animation:none}.se-tk .tk-vp{overflow-x:auto}}"+
    /* Otras webs y pie comun */
    ".se-leg{text-align:center;font-size:12.5px;color:var(--mut);padding:4px 16px 18px}.se-ow .se-leg a{display:inline;background:none;border:0;border-radius:0;overflow:visible;color:var(--mut);text-decoration:none;margin:0 4px}.se-ow .se-leg a:hover{color:var(--acc)}.se-leg span{display:block;margin-top:4px;font-size:11.5px}"+
    ".se-ow{margin:34px 28px 0;padding:18px 0 0;border-top:1px solid var(--line)}"+
    ".se-ow h3{font-size:13px;text-transform:uppercase;letter-spacing:1px;color:var(--blue);margin:0 0 10px}"+
    ".se-ow .vp{overflow:hidden;border-radius:14px}"+
    ".se-ow .g{display:flex;transition:transform .8s ease}"+
    ".se-ow .g>a{flex:0 0 calc(50% - 6px);margin-right:12px;display:grid!important;grid-template-columns:1.1fr 1fr;min-height:210px}"+
    ".se-ow .g>a .im{height:auto!important;min-height:210px}"+
    ".se-ow .g>a .tx{display:flex!important;flex-direction:column;justify-content:center;padding:18px 20px!important}"+
    ".se-ow .g>a b{font-size:20px!important} .se-ow .g>a span.tx>span{font-size:14px!important}"+
    ".se-ow .dots{display:flex;gap:6px;justify-content:center;margin-top:10px}"+
    ".se-ow .dots button{width:9px;height:9px;border-radius:50%;border:0;background:var(--line);cursor:pointer;padding:0}"+
    ".se-ow .dots button.on{background:var(--acc);width:22px;border-radius:5px}"+
    "@media(max-width:900px){.se-ow .g>a{flex-basis:100%;grid-template-columns:1fr}.se-ow .g>a .im{min-height:160px}}"+
    "@media(prefers-reduced-motion:reduce){.se-ow .g{transition:none}.se-ow .g>a .im{animation:none}}"+
    ".se-ow a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;text-decoration:none;color:var(--txt)}"+
    ".se-ow a .im{display:block;height:150px;background:linear-gradient(135deg,#0f2a1d,#1e7a4c 60%,#8a6a00);background-size:cover;background-position:center}"+
    ".se-ow a .im.ic{background-size:72px,cover;background-repeat:no-repeat,no-repeat;background-position:center,center}"+
    ".se-ow a .tx{display:block;padding:12px 16px 14px}"+
    ".se-ow a:hover{border-color:var(--acc)}"+
    ".se-ow a b{display:block;font-size:16px} .se-ow a span{display:block;font-size:13px;color:var(--mut);margin:3px 0 6px} .se-ow a i{font-style:normal;font-size:13px;font-weight:700;color:var(--acc)}"+
    ".se-resp{text-align:center;font-size:12px;color:var(--mut);padding:14px 28px 4px}"+
    /* Terminos del glosario enlazados */
    "a.se-term{color:inherit;text-decoration:underline dotted;text-underline-offset:3px;text-decoration-color:var(--acc)}"+
    "a.se-term:hover{color:var(--acc)}"+
    "@media(max-width:720px){.se-ow{margin:26px 16px 0}.se-tk{font-size:12px}#top .se-btn{padding:0 8px;font-size:12px}#top .se-logo{font-size:17px}}"+
    "@media(max-width:720px){#top .se-row{padding:10px 16px 4px}#top nav{padding:0 8px;gap:0;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}#top nav::-webkit-scrollbar{display:none}#top nav a{font-size:13px;padding:8px 8px}"+
      ".se-wrap{padding:0 16px}}";
  var st=document.createElement("style"); st.textContent=css; document.head.appendChild(st);

  /* ---------- modo dia / noche ---------- */
  function temaGuardado(){ try{ return localStorage.getItem("tema"); }catch(e){ return null; } }
  function temaInicial(){ var g=temaGuardado(); if(g==="light"||g==="dark") return g;
    try{ return window.matchMedia&&window.matchMedia("(prefers-color-scheme: light)").matches?"light":"dark"; }catch(e){ return "dark"; } }
  function aplicarTema(t){ if(t==="light") document.documentElement.setAttribute("data-theme","light"); else document.documentElement.removeAttribute("data-theme"); }
  aplicarTema(temaInicial());
  window.cambiarTema=function(){ var t=document.documentElement.getAttribute("data-theme")==="light"?"dark":"light";
    aplicarTema(t); try{ localStorage.setItem("tema",t); }catch(e){} var b=document.getElementById("se-th"); if(b) b.textContent=t==="light"?"🌙":"☀️"; };

  /* ---------- columnas laterales de noticias ---------- */
  var NEWS=null, pedido=false, ultimo={lang:"es",act:"home"};
  var DEPS={futbol:1,tenis:1,baloncesto:1,hockey:1,americano:1,mma:1,beisbol:1,voleibol:1,rugby:1};
  function esc(s){ return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];}); }
  function hace(iso,t){ var m=Math.round((Date.now()-Date.parse(iso))/60000); if(!(m>=0)) return "";
    return m<60 ? t.ago_m.replace("%d",m) : t.ago_h.replace("%d",Math.round(m/60)); }
  function tarjeta(x,t,peq){
    if(!/^https?:\/\//.test(x.url)) return "";
    var img=(x.img&&/^https:\/\//.test(x.img))?'<img src="'+esc(x.img)+'" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.classList.remove(\'sm\');this.remove()">':'';
    return '<a class="se-n'+(peq&&img?' sm':'')+'" href="'+esc(x.url)+'" target="_blank" rel="noopener nofollow">'+img
      +'<div class="b"><div class="s"><b>'+esc(x.fuente)+'</b> · '+esc(hace(x.fecha,t))+'</div><div class="h">'+esc(x.t)+'</div></div></a>';
  }
  function montarLados(){
    var m=document.querySelector("main"); if(!m||document.querySelector(".se-wrap")) return;
    var w=document.createElement("div"); w.className="se-wrap"; m.parentNode.insertBefore(w,m); w.appendChild(m);
    var r=document.createElement("aside"); r.className="se-side"; r.id="se-right"; w.appendChild(r);
    var l=document.createElement("aside"); l.className="se-side se-left"; l.id="se-left"; w.insertBefore(l,m);
  }
  function pintarLados(){
    var l0=document.getElementById("se-left");
    if(l0&&ultimo.act!=="home") pintarPicks(l0,TX[ultimo.lang]||TX.es);
    if(!NEWS) return;
    var t=TX[ultimo.lang]||TX.es, all=NEWS[ultimo.lang]||NEWS.es||[], act=ultimo.act;
    var dep=DEPS[act]?act:null, lista=all;
    if(dep){ var propias=all.filter(function(x){return x.dep===dep;}); lista=propias.concat(all.filter(function(x){return x.dep!==dep;})); }
    /* se alternan los medios (AS, Marca, Mundo Deportivo...) para que salgan todos, no solo uno */
    function alternar(l){ var g={}, fs=[], out=[];
      l.forEach(function(x){ if(!g[x.fuente]){ g[x.fuente]=[]; fs.push(x.fuente); } g[x.fuente].push(x); });
      for(var i=0; out.length<l.length; i++){ fs.forEach(function(f){ if(g[f][i]) out.push(g[f][i]); }); }
      return out; }
    var orden=dep ? alternar(lista.filter(function(x){return x.dep===dep;})).concat(alternar(lista.filter(function(x){return x.dep!==dep;})))
                  : alternar(lista);
    var r=document.getElementById("se-right"), l=document.getElementById("se-left");
    var titulo=dep?(t.newsof+" "+t[dep].toLowerCase()):t.news;
    if(act!=="home") l=null;
    if(l){
      var izq=orden.filter(function(x,i){return i%2===0;}).slice(0,8), der=orden.filter(function(x,i){return i%2===1;}).slice(0,12);
      l.innerHTML='<h3>'+t.news+'</h3><div class="se-list">'+izq.map(function(x,i){return tarjeta(x,t,i>=3);}).join("")+'</div>';
      if(r) r.innerHTML='<h3>'+t.more+'</h3><div class="se-list">'+der.map(function(x,i){return tarjeta(x,t,i>=2);}).join("")+'</div>';
    } else if(r){
      r.innerHTML=orden.length?'<h3>'+esc(titulo)+'</h3><div class="se-list">'+orden.slice(0,12).map(function(x,i){return tarjeta(x,t,i>=3);}).join("")+'</div>':"";
    }
  }
  /* ---------- columna izquierda: pronosticos destacados (datos reales de data/) ---------- */
  var PK=null, pkPedido=false;
  var LG_DEP={nba:"baloncesto",euroliga:"baloncesto",eurocup:"baloncesto",ncaab:"baloncesto",wnba:"baloncesto",nhl:"hockey",ncaah:"hockey",
              nfl:"americano",ncaaf:"americano",ufc:"mma",mlb:"beisbol",voley:"voleibol",rug_6n:"rugby",rug_prem:"rugby",rug_top14:"rugby",rug_urc:"rugby",rug_cc:"rugby",rug_super:"rugby",lol:"esports"};
  var ICO={futbol:"⚽",tenis:"🎾",baloncesto:"🏀",hockey:"🏒",americano:"🏈",mma:"🥋",beisbol:"⚾",voleibol:"🏐",rugby:"🏉",esports:"🎮",motor:"🏁",golf:"⛳"};
  function jget(f){ return fetch("data/"+f+"?v="+Date.now()).then(function(r){ if(!r.ok) throw 0; return r.json(); }).catch(function(){ return null; }); }
  function cargarPicks(){
    if(pkPedido) return; pkPedido=true;
    var lgs=Object.keys(LG_DEP);
    Promise.all([jget("predicciones.json"),jget("cuotas.json"),jget("tenis.json")].concat(lgs.map(function(lg){ return jget("equipos_"+lg+".json"); })).concat([jget("carreras_f1.json"),jget("carreras_motogp.json"),jget("carreras_golf_pga.json"),jget("carreras_golf_dp.json"),jget("carreras_nascar.json")]))
    .then(function(r){
      var out=[], ahora=Date.now(), lim=ahora+36*3600*1000;
      function ok(f){ var x=Date.parse(f); return x>ahora && x<lim; }
      var fc=(r[1]&&r[1].partidos)||{};
      ((r[0]&&r[0].predicciones)||[]).forEach(function(p){ if(!ok(p.fecha)) return;
        var pr={"1":p.p_local,"X":p.p_empate,"2":p.p_visitante}, k="1"; if(pr.X>pr[k]) k="X"; if(pr["2"]>pr[k]) k="2";
        var c=fc[String(p.id)], mj=c&&c.mejor&&c.mejor[k];
        out.push({dep:"futbol",comp:p.liga,fecha:p.fecha,a:p.local,b:p.visitante,pick:k==="1"?p.local:(k==="2"?p.visitante:"X"),prob:pr[k],
          c:mj?mj.c:null,casa:mj?mj.casa:null,url:"futbol.html"}); });
      ((r[2]&&r[2].predicciones)||[]).forEach(function(q){ if(!ok(q.fecha)) return;
        var k=q.p1>=q.p2?"1":"2", mj=q.cuota&&q.cuota.mejor&&q.cuota.mejor[k];
        out.push({dep:"tenis",comp:q.torneo,fecha:q.fecha,a:q.j1,b:q.j2,pick:k==="1"?q.j1:q.j2,prob:Math.max(q.p1,q.p2),
          c:mj?mj.c:null,casa:mj?mj.casa:null,url:"tenis.html"}); });
      lgs.forEach(function(lg,i){ var d=r[3+i]; if(!d) return; var dep=LG_DEP[lg];
        (d.predicciones||[]).forEach(function(e){ if(!ok(e.fecha)) return;
          var k=e.pl>=e.pv?"L":"V", mj=e.cuota&&e.cuota.mejor&&e.cuota.mejor[k];
          out.push({dep:dep,comp:d.liga||lg.toUpperCase(),fecha:e.fecha,a:e.local,b:e.visitante,pick:k==="L"?e.local:e.visitante,
            prob:Math.max(e.pl,e.pv),c:mj?mj.c:null,casa:mj?mj.casa:null,url:"equipos.html?dep="+dep+"&liga="+lg}); }); });
      var nc=3+lgs.length;
      [["f1",r[nc]],["motogp",r[nc+1]],["golf_pga",r[nc+2]],["golf_dp",r[nc+3]],["nascar",r[nc+4]]].forEach(function(z){ var c=z[1], p=c&&c.proximo; if(!p||!p.pilotos||!p.pilotos.length||p.en_juego||!ok(p.fecha)) return;
        var f=p.pilotos[0]; out.push({dep:z[0].indexOf("golf")===0?"golf":"motor",comp:c.nombre,fecha:p.fecha,a:p.nombre,b:"",pick:f.n,prob:f.pw,c:null,casa:null,url:"carreras.html?serie="+z[0]}); });
      PK=out; window.SE_PICKS=out; try{ document.dispatchEvent(new Event("se-picks")); }catch(e){} pintarLados(); pintarBarra();
    });
  }
  function cuando(iso,t,lang){ var d=new Date(iso), hoy=new Date(), man=new Date(Date.now()+86400000);
    var h=d.toLocaleTimeString(lang==="es"?"es-ES":"en-GB",{hour:"2-digit",minute:"2-digit"});
    if(d.toDateString()===hoy.toDateString()) return t.today+" "+h;
    if(d.toDateString()===man.toDateString()) return t.tomorrow+" "+h;
    return d.toLocaleDateString(lang==="es"?"es-ES":"en-GB",{weekday:"short",day:"numeric"})+" "+h; }
  function pintarPicks(l,t){
    if(!PK){ l.innerHTML='<h3>'+t.picks+'</h3><div class="se-empty">…</div>'; return; }
    var dep=DEPS[ultimo.act]?ultimo.act:null, cnt={}, sel=[];
    var orden=PK.slice().sort(function(a,b){ return b.prob-a.prob; });
    if(dep) orden=orden.filter(function(x){return x.dep===dep;}).concat(orden.filter(function(x){return x.dep!==dep;}));
    orden.forEach(function(x){ var lim=(dep&&x.dep===dep)?6:2; cnt[x.dep]=(cnt[x.dep]||0)+1; if(cnt[x.dep]<=lim&&sel.length<12) sel.push(x); });
    if(!sel.length){ l.innerHTML='<h3>'+t.picks+'</h3><div class="se-empty">'+t.nopicks+'</div>'; return; }
    l.innerHTML='<h3>'+t.picks+'</h3>'+sel.map(function(x){
      var nom=x.pick==="X"?t.draw:x.pick;
      return '<a class="se-pk" href="'+esc(x.url)+'"><div class="se-ps">'+(ICO[x.dep]||"")+' '+esc(x.comp||"")+' · '+esc(cuando(x.fecha,t,ultimo.lang))+'</div>'
        +'<div class="se-pm">'+esc(x.a)+(x.b?' – '+esc(x.b):'')+'</div>'
        +'<div class="se-pp"><span>'+t.pick+': <strong>'+esc(nom)+'</strong></span><b>'+Math.round(x.prob*100)+'%</b></div>'
        +'<div class="se-pbar"><i style="width:'+Math.round(x.prob*100)+'%"></i></div>'
        +(x.c?'<div class="se-pc">'+t.odds+' '+String(x.c.toFixed(2)).replace(".",ultimo.lang==="es"?",":".")+(x.casa?' '+t.at+' '+esc(window.seCasa(x.casa,ultimo.lang)):'')+'</div>':'')+'</a>';
    }).join("")+'<a class="se-pk" style="border-left-color:var(--blue);text-align:center;font-weight:700;font-size:13px" href="index.html">'+t.allpicks+'</a>';
  }

  function cargarNoticias(){
    if(pedido) return; pedido=true;
    fetch("data/noticias.json?v="+Date.now()).then(function(r){ if(!r.ok) throw 0; return r.json(); })
      .then(function(j){ NEWS=j; pintarLados(); }).catch(function(){ NEWS=null; });
  }

  /* ---------- cabecera ---------- */
  (function(){ try{ if(!document.querySelector("link[rel=icon]")){ var l=document.createElement("link"); l.rel="icon"; l.type="image/svg+xml"; l.href="img/icono.svg"; document.head.appendChild(l); } }catch(e){} })();
  document.addEventListener("click",function(){ var d=document.querySelector("#top .se-dd.abierto"); if(d) d.classList.remove("abierto"); });
  /* Pestaña, descripción y vista al compartir en el idioma del visitante (páginas que no lo hacían solas) */
  var META_EN={
    "premium":["SportEVLab Premium · Every prediction on Telegram and email","SportEVLab Premium: every prediction of the day across 12 sports on Telegram, live results and a daily email. Calculated from real results."],
    "stats":["SportEVLab · Statistics","SportEVLab's public track record: how many predictions we get right in each sport, compared with the sportsbooks and with a simple rule."],
    "cuenta":["SportEVLab · My account","Your SportEVLab space: your favourite sports and teams, your predictions and your email and Telegram alerts, in English or Spanish."],
    "guia":["SportEVLab · Guide","SportEVLab guide: how to read our predictions, probabilities and odds, step by step."],
    "futbol":["SportEVLab · Football","Football predictions for the top leagues: probabilities for 1X2, double chance, over 2.5 goals and both teams to score, with the best odds and our real track record."],
    "tenis":["SportEVLab · Tennis","ATP and WTA tennis predictions: each match's win probability by surface and form, with real odds and statistics."],
    "legal":["SportEVLab · Legal","Privacy policy, cookie policy, legal notice and responsible gambling at SportEVLab (Community16 LLC)."],
    "motor":["SportEVLab · Motorsport","Formula 1, MotoGP, NASCAR and golf predictions: each driver's and player's chances of winning, a podium and the top 10, from our own engine tested on real races."],
    "golf":["SportEVLab · Golf","Formula 1, MotoGP, NASCAR and golf predictions: each driver's and player's chances of winning, a podium and the top 10, from our own engine tested on real races."]
  };
  var META_ES=null;
  function metaIdioma(lang,activo){
    try{
      var k=activo; if(/carreras\.html$/.test(location.pathname)) k=(activo==="golf"?"golf":"motor");
      var en=META_EN[k]; if(!en) return;
      var d=document.querySelector('meta[name="description"]'), ot=document.querySelector('meta[property="og:title"]'), od=document.querySelector('meta[property="og:description"]');
      if(!META_ES) META_ES=[document.title,d?d.content:"",ot?ot.content:"",od?od.content:""];
      var v=lang==="en"?[en[0],en[1],en[0],en[1]]:META_ES;
      document.title=v[0]; if(d) d.content=v[1]; if(ot) ot.content=v[2]; if(od&&v[3]) od.content=v[3];
    }catch(e){}
  }
  window.navRender=function(lang,activo){
    ultimo={lang:lang,act:activo};
    metaIdioma(lang,activo);
    var el=document.getElementById("top"); if(!el) return;
    var t=TX[lang]||TX.es, n="";
    for(var i=0;i<ITEMS.length;i++){ var it=ITEMS[i];
      n+='<a href="'+it[1]+'"'+(it[0]===activo?' class="on"':'')+'>'+it[2]+' '+t[it[0]]+'</a>'; }
    el.innerHTML='<div class="se-row"><a class="se-logo" href="index.html"><img src="img/icono.svg" alt="" width="34" height="34"><i style="font-style:normal">Sport<span>EV</span><b>Lab</b></i></a>'
      +'<div class="se-r"><a class="se-btn se-prem'+(activo==="premium"?' on':'')+'" href="premium.html">💎 Premium</a>'
      +'<a class="se-btn'+(activo==="diario"?' on':'')+'" href="'+(lang==="en"?"diario/en/":"diario/")+'">📰 '+t.diario+'</a>'
      +'<a class="se-btn'+(activo==="aprender"?' on':'')+'" href="aprender.html">🎓 '+t.aprender+'</a>'
      +'<a class="se-btn'+(activo==="records"?' on':'')+'" href="records.html">🏆 '+t.records+'</a>'
      +(function(){ var u=null; try{u=localStorage.getItem("se_user");}catch(e){}
        if(u===null) return '<a class="se-btn se-acc'+(activo==="cuenta"?' on':'')+'" href="cuenta.html">👤 '+t.entrar+'</a>';
        u=String(u).replace(/[<>&"']/g,"").slice(0,16);
        var h=["cuenta.html#espacio","cuenta.html#favoritos","cuenta.html#avisos","cuenta.html#ajustes","cuenta.html#salir"];
        return '<div class="se-dd"><button class="se-btn se-acc" onclick="event.stopPropagation();this.parentNode.classList.toggle(\'abierto\')">👤 '+(u||t.micuenta)+' ▾</button>'
          +'<div class="se-ddm">'+(function(){ var ad=false; try{ ad=localStorage.getItem("se_admin")==="1"; }catch(e){}
              return ad?'<a href="cuenta.html#panel">🛠 Panel de control</a>':''; })()
          +t.dd.map(function(x,i){ return '<a href="'+h[i]+'"'+(i===4?' class="sal"':'')+'>'+x+'</a>'; }).join("")+'</div></div>'; })()
      +'<button id="se-th" class="se-th" onclick="cambiarTema()" title="'+t.tema+'">'
      +(document.documentElement.getAttribute("data-theme")==="light"?"🌙":"☀️")+'</button>'
      +'<div class="se-lang"><button class="'+(lang==="es"?"on":"")+'" onclick="setLang(\'es\')">ES</button>'
      +'<button class="'+(lang==="en"?"on":"")+'" onclick="setLang(\'en\')">EN</button></div></div></div><nav>'+n+'</nav>';
    if(activo!=="guia"&&activo!=="aprender"&&activo!=="records"&&activo!=="cuenta"&&activo!=="legal"&&activo!=="premium"&&activo!=="diario"){ montarLados(); cargarNoticias(); if(activo!=="home") cargarPicks(); pintarLados(); }
    montarBarra(); cargarPicks(); pintarBarra(); montarPie(); enlazarTerminos();
  };

  /* ---------- barra en movimiento: partidos en juego, nuestros pronosticos y el acierto de hoy ---------- */
  var TK_LIVE=[], TK_HOY=null, tkPedido=false, tkFirma="";
  var TK_F=[["⚽","soccer/esp.1","LaLiga"],["⚽","soccer/eng.1","Premier"],["⚽","soccer/ita.1","Serie A"],["⚽","soccer/ger.1","Bundesliga"],
    ["⚽","soccer/fra.1","Ligue 1"],["⚽","soccer/por.1","Portugal"],["⚽","soccer/uefa.champions","Champions"],["🏀","basketball/nba","NBA"],
    ["🏀","basketball/mens-college-basketball","NCAA","groups=50&limit=300"],["🏒","hockey/nhl","NHL"],["🏈","football/nfl","NFL"],
    ["🏈","football/college-football","NCAA","groups=80&limit=300"],["🏐","volleyball/womens-college-volleyball","NCAA","limit=300"]];
  function montarBarra(){
    if(document.getElementById("se-tk")) return;
    var top=document.getElementById("top"); if(!top) return;
    var d=document.createElement("div"); d.className="se-tk"; d.id="se-tk";
    d.innerHTML='<div class="tk-lab" id="se-tk-lab"></div><div class="tk-vp"><div class="tk-tr" id="se-tk-tr"></div></div>';
    top.parentNode.insertBefore(d,top.nextSibling);
    if(!tkPedido){ tkPedido=true; cargarBarra(); setInterval(cargarBarra,60000); }
  }
  function cargarBarra(){
    Promise.all(TK_F.map(function(f){
      return fetch("https://site.api.espn.com/apis/site/v2/sports/"+f[1]+"/scoreboard"+(f[3]?"?"+f[3]:"")).then(function(r){ if(!r.ok) throw 0; return r.json(); })
        .then(function(j){ var o=[]; ((j&&j.events)||[]).forEach(function(ev){ var c=(ev.competitions||[])[0]; if(!c) return; var st=(ev.status||c.status||{}).type||{};
          if(st.state!=="in") return; var h=null,a=null; (c.competitors||[]).forEach(function(x){ if(x.homeAway==="home") h=x; else if(x.homeAway==="away") a=x; });
          if(!h||!a) return; o.push({ic:f[0],lg:f[2],h:(h.team||{}).shortDisplayName||(h.team||{}).displayName,a:(a.team||{}).shortDisplayName||(a.team||{}).displayName,
            gh:h.score,ga:a.score,det:st.shortDetail||""}); }); return o; }).catch(function(){ return []; });
    })).then(function(ls){ TK_LIVE=[].concat.apply([],ls); pintarBarra(); });
    jget("telegram_directo.json").then(function(t){ if(!t) return; var hoy=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Madrid"}), a=0, n=0;
      Object.keys(t.enviados||{}).forEach(function(k){ var v=t.enviados[k]; if(v.dia===hoy){ n++; if(v.ok) a++; } }); TK_HOY=n?{a:a,n:n}:null; pintarBarra(); });
  }
  function pintarBarra(){
    var tr=document.getElementById("se-tk-tr"), lab=document.getElementById("se-tk-lab"); if(!tr) return;
    var t=TX[ultimo.lang]||TX.es, it=[];
    lab.textContent=TK_LIVE.length?"● "+t.tk_live:"⭐ SPORTEVLAB";
    TK_LIVE.slice(0,40).forEach(function(x){ it.push('<a class="tk-it" href="directo.html"><span class="tk-lv">●</span>'+x.ic+' <span class="tk-m">'+esc(x.lg)+'</span> '+esc(x.h)+' <b>'+esc(x.gh)+'-'+esc(x.ga)+'</b> '+esc(x.a)+' <span class="tk-m">'+esc(x.det)+'</span></a>'); });
    if(TK_HOY) it.push('<a class="tk-it" href="estadisticas.html"><span class="tk-g">📈 '+t.tk_today.replace("%a",TK_HOY.a).replace("%n",TK_HOY.n)+'</span></a>');
    (PK||[]).slice().sort(function(a,b){ return b.prob-a.prob; }).slice(0,15).forEach(function(x){
      it.push('<a class="tk-it" href="'+esc(x.url)+'">'+(ICO[x.dep]||"")+' <span class="tk-m">'+esc(x.comp||"")+'</span> '+esc(x.a)+(x.b?' – '+esc(x.b):'')+' · '+t.tk_pick+': <b>'+esc(x.pick==="X"?t.draw:x.pick)+'</b> <span class="tk-g">'+Math.round(x.prob*100)+'%</span></a>'); });
    if(!it.length) it.push('<span class="tk-it tk-m">'+t.tk_wait+'</span>');
    var html=it.join(""), firma=html.length+"|"+it.length;
    if(firma===tkFirma) return; tkFirma=firma;
    tr.innerHTML=html+html;
    tr.style.setProperty("--d",Math.max(40,it.length*7)+"s");
  }

  /* ---------- pie comun: otras webs y aviso de juego responsable ---------- */
  /* imagenes oficiales de cada web (la que cada web publica para compartirse en redes) */
  var WEBS=[
    ["https://equityintrinsic.com/","img/equity-intrinsic.jpg",false,"📈 Equity Intrinsic","ow_eq"],
    ["https://nexusterminalalerts.com/","https://nexusterminalalerts.com/og-image.jpg",false,"📊 Nexus Terminal Alerts","ow_nx"],
    ["https://dazpremiumfit.com/","https://dazpremiumfit.com/cdn/shop/files/f8bc49e2-f715-4a8d-aab8-6fbea8d7f3d4_91f710a0-5d71-463a-b4b0-843f4b06fbf4.jpg?v=1740522264&width=800",false,"👕 DAZ Premium Fit","ow_daz"],
    ["https://www.valmontco.com/","https://www.valmontco.com/cdn/shop/files/Gemini_Generated_Image_rn5qnprn5qnprn5q_332c8c1b-d38f-49f7-b964-fe5d442752d6.png?v=1783524650&width=800",false,"🎓 Valmont &amp; Co.","ow_val"],
    ["https://dazmond.com/","https://dazmond.com/cdn/shop/files/Gemini_Generated_Image_d07g62d07g62d07g.png?v=1785778922&width=800",false,"💎 DAZMOND","ow_dzm"]];
  function montarPie(){
    var t=TX[ultimo.lang]||TX.es, ex=document.getElementById("se-ow");
    if(!ORDEN_WEBS){ ORDEN_WEBS=WEBS.slice(); for(var i=ORDEN_WEBS.length-1;i>0;i--){ var j=Math.floor(Math.random()*(i+1)), x=ORDEN_WEBS[i]; ORDEN_WEBS[i]=ORDEN_WEBS[j]; ORDEN_WEBS[j]=x; } }
    var html='<h3>'+t.ow_t+'</h3><div class="vp"><div class="g" id="se-ow-g">'
      +ORDEN_WEBS.concat(ORDEN_WEBS.slice(0,2)).map(function(w){ return '<a href="'+w[0]+'" target="_blank" rel="noopener"><span class="im'+(w[2]?' ic':'')+'" style="background-image:url(\''+w[1]+'\'),linear-gradient(135deg,#0f2a1d,#1e7a4c 60%,#8a6a00)"></span>'
        +'<span class="tx"><b>'+w[3]+'</b><span>'+t[w[4]]+'</span><i>'+t.ow_go+'</i></span></a>'; }).join("")+'</div></div>'
      +'<div class="dots" id="se-ow-d">'+ORDEN_WEBS.map(function(w,i){ return '<button aria-label="'+(i+1)+'" onclick="seOwIr('+i+')"></button>'; }).join("")+'</div>'
      +'<div class="se-resp">🔞 '+t.resp+'</div>'
      +'<div class="se-leg">'+t.leg.map(function(x,i){ return '<a href="'+["legal.html#privacidad","cookies.html","legal.html#aviso","legal.html#juego"][i]+'">'+x+'</a>'; }).join(" · ")
      +'<span>© '+new Date().getFullYear()+' SportEVLab · Community16 LLC</span></div>';
    // La fila fija «Privacidad / Privacy · Aviso legal / Terms…» (para buscadores) ya sale traducida aqui: se oculta para no repetirla en dos idiomas.
    try{ Array.prototype.forEach.call(document.querySelectorAll("body > p.note"),function(p){ if(p.querySelector('a[href="legal.html#privacidad"]')) p.style.display="none"; }); }catch(e){}
    if(ex){ ex.innerHTML=html; }
    else {
      var d=document.createElement("section"); d.className="se-ow"; d.id="se-ow"; d.innerHTML=html;
      var f=document.querySelector("body > footer");
      if(f) f.parentNode.insertBefore(d,f); else document.body.appendChild(d);
      d.addEventListener("mouseenter",function(){ owPausa=true; }); d.addEventListener("mouseleave",function(){ owPausa=false; });
      setInterval(function(){ if(!owPausa) seOwIr(owI+1); },5500);
      window.addEventListener("resize",function(){ seOwIr(owI%WEBS.length,true); });
    }
    seOwIr(owI,true);
  }
  /* carrusel: avanza solo cada 5,5 s, se para al pasar el raton y vuelve al principio sin salto */
  var ORDEN_WEBS=null, owI=0, owPausa=false;
  window.seOwIr=function(i,sin){
    var g=document.getElementById("se-ow-g"), n=WEBS.length; if(!g) return;
    var paso=g.children[0]?g.children[0].getBoundingClientRect().width+12:0;
    g.style.transition=sin?"none":""; owI=i; g.style.transform="translateX("+(-paso*i)+"px)";
    if(i>=n){ setTimeout(function(){ g.style.transition="none"; owI=i-n; g.style.transform="translateX("+(-paso*owI)+"px)"; pintarDots(); },850); }
    pintarDots();
  };
  function pintarDots(){ var d=document.getElementById("se-ow-d"); if(!d) return; var n=WEBS.length;
    for(var k=0;k<d.children.length;k++) d.children[k].className=(k===owI%n)?"on":""; }

  /* ---------- glosario: los terminos se enlazan solos a su explicacion en Aprender ---------- */
  var TERMS=[
    ["cuota","cuotas?|odds"],["implicita","probabilidad impl[ií]cita|implied probability"],["valor","apuestas? de valor|value bets?|VALOR"],
    ["elo","Elo"],["logloss","logloss"],["brier","Brier"],["favorito","favoritos?|favourites?"],["empate","empates?|draws?"],
    ["parrilla","parrilla de salida|starting grid"],["podio","podios?|podium"],["top10","top 10"],["corte","corte|the cut"],
    ["abandono","abandonos?|retirements?"],["regla","regla sencilla|simple rule"],["prueba","partidos no vistos|carreras no vistas|torneos no vistos|unseen (?:games|races|tournaments)"],
    ["banca","banca|bankroll"],["kelly","Kelly"],["forma","forma reciente|recent form"],["racha","racha|streak"]];
  var termRe=null, termTimer=null, termOcupado=false;
  function enlazarTerminos(){
    if(ultimo.act==="aprender"||ultimo.act==="records") return;
    var main=document.querySelector("main"); if(!main) return;
    if(!termRe){ try{ termRe=new RegExp("(^|[^\\p{L}])("+TERMS.map(function(x){return x[1];}).join("|")+")(?![\\p{L}])","iu"); }catch(e){ return; }
      try{ new MutationObserver(function(){ if(termOcupado) return; clearTimeout(termTimer); termTimer=setTimeout(enlazarTerminos,400); }).observe(main,{childList:true,subtree:true}); }catch(e){} }
    termOcupado=true;
    try{
      var usados={}, w=document.createTreeWalker(main,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
        for(var p=n.parentNode;p&&p!==main;p=p.parentNode){ if(p.classList&&p.classList.contains("se-cta")) return NodeFilter.FILTER_REJECT; var tg=p.nodeName; if(tg==="A"||tg==="BUTTON"||tg==="SCRIPT"||tg==="STYLE"||tg==="TH"||tg==="H1"||tg==="INPUT"||tg==="SELECT") return NodeFilter.FILTER_REJECT; }
        return termRe.test(n.nodeValue)?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP; }});
      var nodos=[]; while(w.nextNode()) nodos.push(w.currentNode);
      document.querySelectorAll("main a.se-term").forEach(function(a){ usados[a.getAttribute("data-t")]=1; });
      nodos.forEach(function(n){
        var m=n.nodeValue.match(termRe); if(!m) return;
        var palabra=m[2], id=null;
        for(var i=0;i<TERMS.length;i++){ if(new RegExp("^(?:"+TERMS[i][1]+")$","i").test(palabra)){ id=TERMS[i][0]; break; } }
        if(!id||usados[id]) return; usados[id]=1;
        var ini=m.index+m[1].length, a=document.createElement("a");
        a.className="se-term"; a.href="aprender.html#"+id; a.setAttribute("data-t",id); a.textContent=palabra;
        a.title=ultimo.lang==="es"?"¿Qué es? Ver en Aprender":"What is it? See Learn";
        var resto=n.splitText(ini); resto.nodeValue=resto.nodeValue.substr(palabra.length); n.parentNode.insertBefore(a,resto);
      });
    }catch(e){}
    setTimeout(function(){ termOcupado=false; },0);
  }
})();

/* ---------- Contenido para usuarios registrados ----------
   Sin cuenta se ve una parte de cada lista de pronosticos; con cuenta (gratis) se ve todo.
   El resto aparece difuminado con un aviso para crear la cuenta. Directo, estadisticas y
   récords se ven siempre completos (nuestro historial es publico). */
(function(){
  function dentro(){ try{ return localStorage.getItem("se_user")!==null; }catch(e){ return false; } }
  function idioma(){ try{ var g=localStorage.getItem("lang"); if(g==="en"||g==="es") return g; return (navigator.language.indexOf("es")===0||/bot|crawl|spider|slurp/i.test(navigator.userAgent))?"es":"en"; }catch(e){ return "es"; } }
  var TXT={es:{t:"🔒 Crea tu cuenta gratis para ver todos los pronósticos",s:"Sin cuenta ves solo los primeros. Con tu cuenta gratis ves todos, eliges tus favoritos y recibes los avisos que quieras.",b:"Crear cuenta gratis",e:"Ya tengo cuenta",
                v:"🔒 El valor detectado es solo para usuarios registrados"},
           en:{t:"🔒 Create your free account to see every prediction",s:"Without an account you only see the first ones. With your free account you see them all, pick your favourites and get the alerts you want.",b:"Create free account",e:"I already have an account",
                v:"🔒 Value picks are for registered users only"}};
  var pag=(location.pathname.split("/").pop()||"index.html").toLowerCase();
  /* Que se muestra gratis en cada pagina: contenedor, elementos y cuantos se ven sin cuenta */
  var REGLAS={
    "futbol.html":[{c:"#content",i:".row",n:4}],
    "tenis.html":[{c:"#m",i:".m",n:4}],
    "equipos.html":[{c:"#m",i:".m",n:4}],
    "carreras.html":[{c:"#m",i:".gp ~ table tr",n:6}],
    "index.html":[{c:"#top-list",i:".list > *",n:5},{c:"#val-list",i:".list > *",n:0,v:1}],
    "":[{c:"#top-list",i:".list > *",n:5},{c:"#val-list",i:".list > *",n:0,v:1}]
  };
  var reglas=REGLAS[pag]; if(!reglas) return;
  try{
    var st=document.createElement("style");
    st.textContent=".se-lock{filter:blur(5px);opacity:.55;pointer-events:none;user-select:none}"
      +".se-cta{margin:14px 0;padding:18px 20px;border-radius:14px;border:1px solid var(--acc);background:linear-gradient(135deg,rgba(34,197,94,.13),rgba(56,189,248,.08));text-align:center}"
      +".se-cta b{display:block;font-size:17px;margin-bottom:4px}.se-cta p{margin:0 0 12px;color:var(--mut);font-size:14px}"
      +".se-cta a{display:inline-block;margin:4px;padding:10px 18px;border-radius:10px;font-weight:700;text-decoration:none;font-size:14px}"
      +".se-cta a.p{background:var(--acc);color:#04130a}.se-cta a.s{border:1px solid var(--line);color:var(--txt)}";
    document.head.appendChild(st);
  }catch(e){}
  function cta(v){
    var t=TXT[idioma()], d=document.createElement("div"); d.className="se-cta";
    d.innerHTML="<b>"+(v?t.v:t.t)+"</b><p>"+t.s+"</p><a class='p' href='cuenta.html'>"+t.b+"</a><a class='s' href='cuenta.html'>"+t.e+"</a>";
    return d;
  }
  var ocupado=false;
  function aplicar(){
    if(ocupado) return; ocupado=true;
    try{
      var libre=dentro();
      reglas.forEach(function(r){
        var c=document.querySelector(r.c); if(!c) return;
        var els=[].slice.call(c.querySelectorAll(r.i)).filter(function(x){ return !x.classList.contains("se-cta") && !(x.querySelector && x.querySelector("th")); });
        c.querySelectorAll(".se-cta").forEach(function(x){ x.parentNode.removeChild(x); });
        els.forEach(function(x,k){
          var bloquear=!libre && k>=r.n;
          x.classList.toggle("se-lock",bloquear);
          var sig=x.nextElementSibling; /* el detalle desplegable del futbol va justo despues */
          if(sig && sig.classList.contains("det")) sig.classList.toggle("se-lock",bloquear);
        });
        if(!libre && els.length>r.n){
          var ancla=els[r.n]; if(ancla.nodeName==="TR"){ ancla=ancla.closest("table"); ancla.parentNode.insertBefore(cta(r.v),ancla.nextSibling); }
          else ancla.parentNode.insertBefore(cta(r.v),ancla);
        }
      });
    }catch(e){}
    setTimeout(function(){ ocupado=false; },0);
  }
  var tm=null;
  function vigilar(){
    var main=document.querySelector("main")||document.body;
    try{ new MutationObserver(function(){ if(ocupado) return; clearTimeout(tm); tm=setTimeout(aplicar,250); }).observe(main,{childList:true,subtree:true}); }catch(e){}
    aplicar();
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",vigilar); else vigilar();
  window.addEventListener("storage",function(){ aplicar(); });
})();

/* ---------- Asistente virtual (chat) ----------
   Boton abajo a la derecha en todas las paginas. Las respuestas las da nuestro asistente en Cloudflare
   (asistente.sportevlab.com) con Gemini, usando solo los datos reales de la web. */
(function(){
  var URL_ASIST="https://sportevlab-asistente.community16jalda.workers.dev/chat";
  function L(){ try{ var g=localStorage.getItem("lang"); if(g==="en"||g==="es") return g; return (navigator.language.indexOf("es")===0||/bot|crawl|spider|slurp/i.test(navigator.userAgent))?"es":"en"; }catch(e){ return "es"; } }
  var TX={es:{tit:"Asistente SportEVLab",sub:"Pregúntame por nuestros pronósticos",ph:"Escribe tu pregunta…",env:"Enviar",
              hola:"👋 ¡Hola! Pregúntame por los pronósticos de hoy, cómo nos fue ayer o cualquier duda de la web.",
              sug:["¿Qué partidos de fútbol hay hoy?","¿Cuál es el pronóstico más claro de hoy?","¿Cómo nos fue ayer?","¿Qué es el valor esperado?"],
              pie:"🔞 Solo +18 · Probabilidades, no garantías",esc:"Escribiendo…",err:"No he podido conectar. Inténtalo de nuevo en un momento.",btn:"Asistente"},
          en:{tit:"SportEVLab assistant",sub:"Ask me about our predictions",ph:"Type your question…",env:"Send",
              hola:"👋 Hi! Ask me about today's predictions, how we did yesterday or anything about the website.",
              sug:["Which football games are on today?","What's today's clearest prediction?","How did you do yesterday?","What is expected value?"],
              pie:"🔞 18+ only · Probabilities, not guarantees",esc:"Typing…",err:"I couldn't connect. Please try again in a moment.",btn:"Assistant"}};
  var hist=[], abierto=false, ocupado=false, caja, lista, campo;
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
  function formato(t){
    var h=esc(t);
    h=h.replace(/\*\*([^*]+)\*\*/g,"<b>$1</b>");
    h=h.replace(/(https?:\/\/[^\s<)]+|sportevlab\.com\/[A-Za-z0-9_.\-?=#&;\/]*)/g,function(u){ var href=u.indexOf("http")===0?u:"https://"+u; return '<a href="'+href.replace(/&amp;/g,"&")+'">'+u+"</a>"; });
    h=h.replace(/(^|\n)\s*[\*\-•]\s+/g,"$1• ");
    return h.replace(/\n/g,"<br>");
  }
  function burbuja(txt,quien){
    var d=document.createElement("div"); d.className="se-cb "+(quien==="user"?"yo":"el");
    d.innerHTML=quien==="user"?esc(txt):formato(txt); lista.appendChild(d); lista.scrollTop=lista.scrollHeight; return d;
  }
  function preguntar(q){
    q=(q||campo.value||"").trim(); if(!q||ocupado) return;
    campo.value=""; burbuja(q,"user"); ocupado=true;
    var esp=burbuja(TX[L()].esc,"model"); esp.classList.add("esp");
    var sug=caja.querySelector(".se-csug"); if(sug) sug.style.display="none";
    fetch(URL_ASIST,{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({pregunta:q,lang:L(),historial:hist.slice(-6),pagina:location.pathname})})
    .then(function(r){ return r.json(); })
    .then(function(d){ var t=d.respuesta||TX[L()].err; esp.classList.remove("esp"); esp.innerHTML=formato(t);
      hist.push({r:"user",t:q}); hist.push({r:"model",t:t}); })
    .catch(function(){ esp.classList.remove("esp"); esp.textContent=TX[L()].err; })
    .then(function(){ ocupado=false; lista.scrollTop=lista.scrollHeight; });
  }
  function montar(){
    if(document.getElementById("se-chat")) return;
    var t=TX[L()];
    var st=document.createElement("style");
    st.textContent="#se-chatb{position:fixed;right:18px;bottom:18px;z-index:9998;border:0;border-radius:30px;padding:13px 18px;background:#22c55e;color:#04130a;font:700 15px system-ui,sans-serif;box-shadow:0 8px 24px rgba(0,0,0,.35);cursor:pointer;display:flex;gap:8px;align-items:center}"
     +"#se-chat{position:fixed;right:18px;bottom:80px;z-index:9999;width:380px;max-width:calc(100vw - 24px);height:560px;max-height:calc(100vh - 110px);display:none;flex-direction:column;background:#0f1522;color:#e5e7eb;border:1px solid #1f2937;border-radius:16px;box-shadow:0 18px 50px rgba(0,0,0,.5);overflow:hidden;font-family:system-ui,sans-serif}"
     +"#se-chat.ab{display:flex}#se-chat .hd{background:#0b0f17;padding:14px 16px;border-bottom:1px solid #1f2937;display:flex;align-items:center;gap:10px}"
     +"#se-chat .hd b{display:block;font-size:15px}#se-chat .hd span{font-size:12px;color:#8b95a7}#se-chat .hd button{margin-left:auto;background:none;border:0;color:#8b95a7;font-size:20px;cursor:pointer}"
     +"#se-chat .ls{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px}"
     +".se-cb{max-width:86%;padding:10px 13px;border-radius:14px;font-size:14px;line-height:1.5;word-wrap:break-word}.se-cb a{color:#38bdf8}"
     +".se-cb.yo{align-self:flex-end;background:#22c55e;color:#04130a;border-bottom-right-radius:4px}.se-cb.el{align-self:flex-start;background:#1a2233;border-bottom-left-radius:4px}"
     +".se-cb.esp{color:#8b95a7;font-style:italic}.se-csug{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px}"
     +".se-csug button{background:#121826;border:1px solid #1f2937;color:#e5e7eb;border-radius:16px;padding:6px 11px;font-size:12.5px;cursor:pointer}.se-csug button:hover{border-color:#22c55e}"
     +"#se-chat .ft{display:flex;gap:8px;padding:10px;border-top:1px solid #1f2937}#se-chat .ft input{flex:1;background:#0b0f17;border:1px solid #1f2937;color:#e5e7eb;border-radius:10px;padding:10px 12px;font-size:14px}"
     +"#se-chat .ft button{background:#22c55e;border:0;color:#04130a;border-radius:10px;padding:0 14px;font-weight:700;cursor:pointer}#se-chat .pie{font-size:11px;color:#8b95a7;text-align:center;padding:0 0 8px}"
     +"@media(max-width:600px){#se-chat{right:12px;left:12px;width:auto;bottom:76px}#se-chatb{right:12px;bottom:12px;padding:12px 15px}}";
    document.head.appendChild(st);
    var b=document.createElement("button"); b.id="se-chatb"; b.innerHTML="💬 <span>"+t.btn+"</span>";
    caja=document.createElement("div"); caja.id="se-chat";
    caja.innerHTML='<div class="hd"><img src="img/icono.svg" width="30" height="30" alt=""><div><b>'+t.tit+'</b><span>'+t.sub+'</span></div><button aria-label="cerrar">✕</button></div>'
      +'<div class="ls"></div><div class="se-csug">'+t.sug.map(function(s){ return '<button>'+esc(s)+'</button>'; }).join("")+'</div>'
      +'<div class="ft"><input type="text" maxlength="600" placeholder="'+t.ph+'"><button>'+t.env+'</button></div><div class="pie">'+t.pie+'</div>';
    document.body.appendChild(caja); document.body.appendChild(b);
    lista=caja.querySelector(".ls"); campo=caja.querySelector(".ft input");
    burbuja(t.hola,"model");
    b.onclick=function(){ abierto=!abierto; caja.classList.toggle("ab",abierto); if(abierto) setTimeout(function(){ campo.focus(); },50); };
    caja.querySelector(".hd button").onclick=function(){ abierto=false; caja.classList.remove("ab"); };
    caja.querySelector(".ft button").onclick=function(){ preguntar(); };
    campo.addEventListener("keydown",function(e){ if(e.key==="Enter") preguntar(); });
    [].forEach.call(caja.querySelectorAll(".se-csug button"),function(x){ x.onclick=function(){ preguntar(x.textContent); }; });
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",montar); else montar();
})();
