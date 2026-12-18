/* SportEVLab - paginas de busqueda (EN y ES): pinta los pronosticos de una liga con los datos que el motor
   actualiza solo (data/*.json). Cada pagina define window.LANDING = {lang, liga, archivos, futbol, otra}. */
(function(){
  var C=window.LANDING||{}, L=C.lang==="en"?"en":"es", GRATIS=5;
  var TX={
    en:{pick:"Pick",win:"win probability",odds:"best odds found",home:"Home",away:"Away",draw:"Draw",
        none:"No games in the next 3 days. This page updates on its own every few hours with the next games.",
        rec:"Live record in this league",recn:"predictions published before kick-off and already settled",
        last:"Latest results",hit:"✅ correct",miss:"❌ wrong",
        lock:"🔒 %n more picks today for Premium members",
        prem:"💎 Get every pick in your private Telegram and inbox",premb:"Go Premium",freeb:"Create a free account",
        loading:"Loading today's picks…",when:"Updated",tz:"All game times in Eastern Time (ET)."},
    es:{pick:"Pronóstico",win:"de probabilidad",odds:"mejor cuota encontrada",home:"Local",away:"Visitante",draw:"Empate",
        none:"No hay partidos en los próximos 3 días. Esta página se actualiza sola cada pocas horas con los siguientes.",
        rec:"Acierto en directo en esta liga",recn:"pronósticos publicados antes del partido y ya resueltos",
        last:"Últimos resultados",hit:"✅ acierto",miss:"❌ fallo",
        lock:"🔒 %n pronósticos más hoy para socios Premium",
        prem:"💎 Recibe todos los pronósticos en tu Telegram privado y tu correo",premb:"Hazte Premium",freeb:"Crear cuenta gratis",
        loading:"Cargando los pronósticos de hoy…",when:"Actualizado",tz:"horas en tu zona horaria"}}[L];
  function esc(s){ return String(s==null?"":s).replace(/[&<>"]/g,function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
  function pc(x){ return Math.round(x*100)+" %"; }
  function us(d){ if(!d||d<=1) return ""; return d>=2?"+"+Math.round((d-1)*100):"-"+Math.round(100/(d-1)); }
  function dec(d){ return L==="es"?d.toFixed(2).replace(".",","):d.toFixed(2); }
  function cuota(c){ if(!c||!c.c) return ""; return L==="en"?us(c.c)+" ("+esc(c.casa)+")":dec(c.c)+" · "+us(c.c)+" ("+esc(c.casa)+")"; }
  var OPH={weekday:"short",month:"short",day:"numeric",hour:"numeric",minute:"2-digit"};
  function local(f){ return new Date(f).toLocaleString(L==="en"?"en-US":"es-ES",OPH); }
  /* En ingles (publico de EE. UU.) la hora va en hora del Este (ET), como en ESPN o las casas de EE. UU.; la hora local queda al pasar el raton. */
  function hora(f){ if(L!=="en") return local(f); try{ return new Date(f).toLocaleString("en-US",{weekday:"short",month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZone:"America/New_York"})+" ET"; }catch(e){ return local(f); } }
  function dentro(){ try{ return localStorage.getItem("se_user")!==null; }catch(e){ return false; } }
  function get(f){ return fetch("data/"+f+".json?v="+Math.floor(Date.now()/600000)).then(function(r){ return r.ok?r.json():null; }).catch(function(){ return null; }); }

  function filas(datos){
    var ahora=Date.now(), lim=ahora+3*86400000, out=[], rec={n:0,a:0}, ult=[];
    datos.forEach(function(d){
      if(!d) return;
      if(C.futbol){
        var cu=(d.cuotas&&d.cuotas.partidos)||{};
        (d.pred.predicciones||[]).forEach(function(p){
          if(C.ligas&&C.ligas.indexOf(p.liga)<0) return;
          var t=Date.parse(p.fecha); if(!(t>=ahora-2*3600000&&t<=lim)) return;
          var pr={"1":p.p_local,"X":p.p_empate,"2":p.p_visitante}, k=Object.keys(pr).sort(function(a,b){ return pr[b]-pr[a]; })[0];
          var c=cu[String(p.id)], mj=c&&c.mejor&&c.mejor[k];
          out.push({t:t,comp:p.liga,a:p.local,b:p.visitante,pick:k==="1"?p.local:(k==="2"?p.visitante:TX.draw),p:pr[k],c:mj});
        });
        var e=d.stats||{}; if(e.resueltas){ rec.n+=e.resueltas; rec.a+=e.resueltas*(e.acierto||0); }
        return;
      }
      (d.predicciones||[]).forEach(function(r){
        var t=Date.parse(r.fecha); if(!(t>=ahora-2*3600000&&t<=lim)||r.resultado) return;
        var k=r.pl>=r.pv?"L":"V", mj=r.cuota&&r.cuota.mejor&&r.cuota.mejor[k];
        out.push({t:t,comp:d.liga||C.liga,a:r.local,b:r.visitante,pick:k==="L"?r.local:r.visitante,p:Math.max(r.pl,r.pv),c:mj});
      });
      var dd=d.directo||{}; if(dd.resueltas){ rec.n+=dd.resueltas; rec.a+=dd.aciertos||0; }
      (d.recientes||[]).forEach(function(r){ if(r.resultado){ var k=r.pl>=r.pv?"L":"V"; ult.push({t:Date.parse(r.fecha),a:r.local,b:r.visitante,m:r.marcador,ok:k===r.resultado,pick:k==="L"?r.local:r.visitante}); } });
    });
    out.sort(function(x,y){ return y.p-x.p; });
    ult.sort(function(x,y){ return y.t-x.t; });
    return {px:out,rec:rec,ult:ult.slice(0,8)};
  }

  function pintar(R){
    var el=document.getElementById("lp-picks"); if(!el) return;
    var h="";
    if(!R.px.length) h='<p class="lp-none">'+TX.none+'</p>';
    else {
      var vis=dentro()?R.px.length:Math.min(GRATIS,R.px.length);
      h='<table class="lp-t"><tr><th></th><th>'+(L==="en"?"Game":"Partido")+'</th><th>'+TX.pick+'</th><th style="text-align:right">%</th></tr>';
      R.px.forEach(function(x,i){
        if(i>=vis+3) return;
        var lock=i>=vis;
        h+='<tr'+(lock?' class="lp-lock"':'')+'><td class="lp-h" title="'+esc(local(x.t))+'">'+esc(hora(x.t))+'</td><td>'+esc(x.a)+' – '+esc(x.b)+'<br><small>'+esc(x.comp)+'</small></td>'
          +'<td><b>'+esc(x.pick)+'</b>'+(x.c?'<br><small>'+TX.odds+': '+cuota(x.c)+'</small>':'')+'</td><td class="lp-p">'+pc(x.p)+'</td></tr>';
      });
      h+='</table>';
      if(vis<R.px.length) h+='<div class="lp-more">'+TX.lock.replace("%n",R.px.length-vis)+' · <a href="cuenta.html">'+TX.freeb+'</a></div>';
      h+='<p class="lp-tz">'+TX.tz+'</p>';
    }
    el.innerHTML=h;
    var tzs=document.getElementById("lp-tzs"); if(tzs&&R.px.length) tzs.parentNode.removeChild(tzs);
    var r=document.getElementById("lp-rec");
    if(r) r.innerHTML=R.rec.n?'<div class="lp-k"><b>'+pc(R.rec.a/R.rec.n)+'</b><span>'+TX.rec+' · '+R.rec.n+' '+TX.recn+'</span></div>':"";
    var u=document.getElementById("lp-ult");
    if(u) u.innerHTML=R.ult.length?'<h2>'+TX.last+'</h2><ul class="lp-u">'+R.ult.map(function(x){ return '<li><span>'+esc(x.a)+' '+esc(x.m||"")+' '+esc(x.b)+' · '+TX.pick+': '+esc(x.pick)+'</span><span>'+(x.ok?TX.hit:TX.miss)+'</span></li>'; }).join("")+'</ul>':"";
  }

  var pide=C.futbol?[Promise.all([get("predicciones"),get("cuotas"),get("estadisticas")]).then(function(v){ return {pred:v[0]||{},cuotas:v[1],stats:v[2]}; })]
                   :(C.archivos||[]).map(get);
  Promise.all(pide).then(function(ds){ pintar(filas(ds)); });
  window.setLang=function(l){ if(l!==L&&C.otra) location.href=C.otra; };
  if(window.navRender) navRender(L,"diario");
})();
