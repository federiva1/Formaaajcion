/* Identidad visual de los clubes y ficha nativa de ambos equipos. */
const claveClub = nombre => String(nombre).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
const clubesArchivo = {
  argentinosjuniors:{nombre:'Argentinos Juniors',sigla:'AAAJ',escudo:'fotosEscudos/argentinosjuniors.png',color:'#be1529',oscuro:'#7b0b1b',tema:'bicho'},
  ferrocarriloeste:{nombre:'Ferro Carril Oeste',sigla:'FCO',escudo:'assets/escudos-historia/ferro.svg',color:'#087945',oscuro:'#03482a'},
  vascodagama:{nombre:'Vasco da Gama',sigla:'VAS',escudo:'assets/escudos-historia/vasco.svg',color:'#25282b',oscuro:'#08090b',tema:'vasco'},
  fluminense:{nombre:'Fluminense',sigla:'FLU',escudo:'assets/escudos-historia/fluminense.svg',color:'#8b233e',oscuro:'#174739',tema:'flu'},
  clubblooming:{nombre:'Blooming',sigla:'BLO',escudo:'assets/escudos-historia/blooming.svg',color:'#157da6',oscuro:'#074460'},
  americadecali:{nombre:'América de Cali',sigla:'AME',escudo:'assets/escudos-historia/america.svg',color:'#d2222e',oscuro:'#88141b'},
  independiente:{nombre:'Independiente',sigla:'CAI',escudo:'fotosEscudos/independiente.png',color:'#bb1828',oscuro:'#720c18'}
};
const otrosEscudos = {bocajuniors:'bocajuniors',riverplate:'riverplate',sanlorenzo:'sanlorenzo',velezsarsfield:'velezsarsfield',rosariocentral:'rosariocentral',newellsoldboys:'newellsoldboys',huracan:'huracan',lanus:'lanus',racingclub:'racingclub',platense:'clubatleticoplatense',tigre:'tigre',atleticotucuman:'atleticotucuman',estudianteslaplata:'estudiantes',gimnasiayesglaplata:'gimnasialp',union:'union',tallerescordoba:'talleres',institutocordoba:'instituto',banfield:'banfield'};
const aliasClub = {cabanfield:'banfield',estudianteslp:'estudianteslaplata',gimnasiayesgrimalp:'gimnasialp',gimnasiayesgrimalaplata:'gimnasialp',belgranocordoba:'belgrano',centralnortesalta:'centralnorte',sanmartintucuman:'sanmartintucuman'};
Object.assign(aliasClub,{gimnasiayesglaplata:'gimnasialp',estudiantesbsaires:'estudiantesba',estudiantesbuenosaires:'estudiantesba',atlledesmajujuy:'ledesma',altoshornoszapla:'zapla',huracancomodororivadavia:'huracancr',indeprivadaviamza:'independienterivadavia',sanlorenzomdp:'sanlorenzomdp',sanlorenzomardelplata:'sanlorenzomdp',sanmartinmendoza:'sanmartinmendoza'});
// Escudos actuales como identificadores del club; no reconstrucciones de cada época.
const identidadNacional = [
 ['bocajuniors','Boca Juniors','bocajuniors','#173d79','#0b244b','#f5be28','franja'],
 ['riverplate','River Plate','riverplate','#f8f8f8','#ffffff','#c71932','banda clara'],
 ['velezsarsfield','Vélez Sarsfield','velezsarsfield','#f8f8f8','#ffffff','#204780','velez clara'],
 ['sanlorenzo','San Lorenzo','sanlorenzo','#17345d','#101f39','#ab2336','rayas'],
 ['rosariocentral','Rosario Central','rosariocentral','#193c75','#11284c','#e6b832','rayas'],
 ['newellsoldboys',"Newell’s Old Boys",'newellsoldboys','#a92232','#721723','#1d2228','mitades'],
 ['huracan','Huracán','huracan','#f9f9f9','#fff','#ba1731','clara'],
 ['lanus','Lanús','lanus','#70233c','#441527','#eee',''],
 ['racingclub','Racing Club','racingclub','#479bc7','#276488','#fff','rayas'],
 ['platense','Platense','clubatleticoplatense','#6b483d','#3e2922','#fff','franja'],
 ['tigre','Tigre','tigre','#214c88','#153360','#bf2838','franja'],
 ['atleticotucuman','Atlético Tucumán','atleticotucuman','#479dc5','#246583','#fff','rayas'],
 ['estudianteslaplata','Estudiantes de La Plata','estudiantes','#ac2235','#741625','#fff','rayas'],
 ['gimnasialp','Gimnasia y Esgrima LP','gimnasialp','#fafafa','#fff','#173b65','franja clara'],
 ['union','Unión','union','#b82d3e','#801e2a','#fff','rayas'],
 ['tallerescordoba','Talleres de Córdoba','talleres','#1b3559','#10223c','#fff','rayas'],
 ['institutocordoba','Instituto','instituto','#b6283c','#7a1b29','#fff','rayas'],
 ['banfield','Banfield','banfield','#20724c','#10462d','#fff','rayas'],
 ['belgrano','Belgrano','belgrano','#2996c1','#166182','#bce7f7',''],
 ['arsenal','Arsenal','@arsenal.svg','#3b9bbe','#25627b','#cc283d','banda'],
 ['atlanta','Atlanta','@atlanta.png','#244785','#172f59','#f2c739','rayas'],
 ['centralnorte','Central Norte','@centralnorte.png','#292d32','#101215','#fff',''],
 ['chacaritajuniors','Chacarita Juniors','@chacarita.svg','#9f2434','#671824','#171c23','rayas'],
 ['colon','Colón','@colon.png','#b22738','#7b1a26','#1a1e25','mitades'],
 ['defenceforce','Defence Force','@defenceforce.png','#b18b20','#755910','#172948','franja'],
 ['godoycruz','Godoy Cruz','@godoycruz.png','#24539b','#163462','#fff','rayas'],
 ['racingcordoba','Racing de Córdoba','@racingcordoba.svg','#4d9dc5','#296587','#fff','rayas'],
 ['sanmartintucuman','San Martín de Tucumán','@sanmartintucuman.svg','#b72b3b','#7d1b28','#fff','rayas'],
 ['temperley','Temperley','@temperley.png','#549bc2','#2b6384','#fff',''],
 ['zapla','Altos Hornos Zapla','@zapla.png','#fafafa','#fff','#222',''],
 ['huracancr','Huracán de Comodoro Rivadavia','@huracancr.png','#fafafa','#fff','#bd152b',''],
 ['allboys','All Boys','@allboys.svg','#f9f9f9','#fff','#111',''],
 ['estudiantesba','Estudiantes de Buenos Aires','@estudiantesba.png','#20242b','#15181e','#fff',''],
 ['quilmes','Quilmes','@quilmes.svg','#fafafa','#fff','#192a4a',''],
 ['ledesma','Atlético Ledesma','@ledesma.png','#295eab','#174377','#fff',''],
 ['sanlorenzomdp','San Lorenzo de Mar del Plata','@sanlorenzomdp.png','#25282d','#141619','#c12434',''],
 ['sanmartinmendoza','San Martín de Mendoza','@sanmartinmendoza.png','#fafafa','#fff','#b31d2d',''],
 ['independienterivadavia','Independiente Rivadavia','independienterivadavia','#192c5a','#10203d','#fff','']
];
identidadNacional.forEach(([key,nombre,archivo,color,oscuro,acento,tema])=>{
 clubesArchivo[key]={nombre,sigla:nombre.slice(0,3),escudo:archivo.startsWith('@')?`assets/escudos-historia/${archivo.slice(1)}`:`fotosEscudos/${archivo}.png`,color,oscuro,acento,tema};
});
function clubArchivo(nombre) {
  const key=aliasClub[claveClub(nombre)]||claveClub(nombre);
  return clubesArchivo[key] || {nombre,sigla:nombre.split(/\s+/).slice(0,3).map(n=>n[0]).join(''),escudo:otrosEscudos[key]?`fotosEscudos/${otrosEscudos[key]}.png`:'',color:'#414852',oscuro:'#222730'};
}
function escudoArchivo(c, pequeno=false) {
  return c.escudo?`<img class="club-crest${pequeno?' small':''}" src="${c.escudo}" alt="Escudo de ${escapar(c.nombre)}" loading="lazy">`:`<span class="club-initials" aria-hidden="true">${escapar(c.sigla)}</span>`;
}
function colorFicha(c) {
  const key=claveClub(c.nombre);
  if(['newellsoldboys','colon','chacaritajuniors'].includes(key)) return '#22252a';
  if(['americadecali','independiente','estudiantesdelaplata','union','instituto','sanmartindetucuman'].includes(key)) return '#fafafa';
  return c.color;
}
function estiloClub(c) {
  const color=colorFicha(c), rgb=color.replace('#','').match(/.{2}/g).map(x=>parseInt(x,16)/255);
  const luminancia=rgb.map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((sum,x,i)=>sum+x*[.2126,.7152,.0722][i],0);
  return `--club:${c.color};--club-dark:${c.oscuro};--club-accent:${c.acento||c.color};--sheet-bg:${color};--sheet-text:${luminancia>.179?'#20242a':'#fff'}`;
}
function minutoArchivo(min) { return min?`${escapar(min)}${/seg/.test(min)?'':'′'}`:''; }
function iconoBalon() {
  return '<svg class="football-icon" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14.5" fill="#fff" stroke="#20242a" stroke-width="1.3"/><path d="m16 9 6.7 4.9-2.6 7.9h-8.2l-2.6-7.9Z M12 2l4 3 4-3 M29 9l-5 .3 1.8 5 M27 25l-2.5-4.5-5 2.5 1 6 M5 25l2.5-4.5 5 2.5-1 6 M3 9l5 .3-1.8 5" fill="#20242a"/><path d="M16 5v4M24 9.3l-1.3 4.6M24.5 20.5l-4.4 1.3M7.5 20.5l4.4 1.3M8 9.3l1.3 4.6M16 30l-4.5-1M16 30l4.5-1" fill="none" stroke="#20242a" stroke-width=".9"/></svg>';
}
function goleadoresPartido(goles,nuestro,club) {
  const autores=goles.filter(g=>g.nuestro===nuestro);
  if(!autores.length) return `<div class="goal-team empty" aria-hidden="true"></div>`;
  return `<section class="goal-team" aria-label="Goles de ${escapar(club.nombre)}"><ul>${autores.map(g=>`<li><strong>${escapar(g.autor)}${g.ec?' <small>(en contra)</small>':''}</strong>${g.min?`<span class="goal-minute">${minutoArchivo(g.min)}</span>`:''}</li>`).join('')}</ul></section>`;
}
function columnaEquipo(c,once,dt,cambios,cond) {
  const orden=[...once], indiceDiego=orden.findIndex(j=>/maradona/i.test(j.nombre));
  if(indiceDiego>=0) { const [diego]=orden.splice(indiceDiego,1); orden.splice(Math.min(9,orden.length),0,diego); }
  return `<section class="team-sheet solid-team" style="${estiloClub(c)}" aria-label="Formación de ${escapar(c.nombre)}">
    <header class="team-sheet-head"><div><span>${cond} · Once inicial</span><h4>${escapar(c.nombre)}</h4></div></header>
    <ol class="team-roster">${orden.map((j,i)=>`<li${/maradona/i.test(j.nombre)?' class="diego-player"':''}><span class="shirt-number">${indiceDiego>=0?i+1:j.n}</span><span>${escapar(j.nombre)}</span></li>`).join('')}</ol>
    ${dt?`<div class="team-coach"><span>DIRECTOR TÉCNICO</span><strong>${escapar(dt)}</strong></div>`:''}
    ${cambios.length?`<div class="team-subs"><h5>Cambios</h5>${cambios.map(x=>`<p><b>${minutoArchivo(x.min)}</b><span>${/maradona/i.test(x.texto)?'<span class="diego-badge">10</span> ':''}${escapar(x.texto).replace(' | Sale ','<br><small>Sale ') + (x.texto.includes(' | Sale ')?'</small>':'')}</span></p>`).join('')}</div>`:''}
  </section>`;
}

etiquetaPartido=function(p) {
  const propio=clubesArchivo.argentinosjuniors, rival=clubArchivo(p.rival);
  const inst=(p.ronda||p.fecha||'').split('|').pop().trim();
  return `<span class="p-inst">${escapar(inst)}</span><span class="fixture-team">${escudoArchivo(propio,true)}<span>Argentinos</span></span><span class="p-res ${(p.pts||'').toLowerCase()}">${escapar(p.res)}</span><span class="fixture-team rival">${escudoArchivo(rival,true)}<span>${escapar(rival.nombre)}</span></span><span class="p-cond">${p.cond==='Local'?'Local':'Visitante'}</span>${!Array.isArray(p.goles)&&p.goles>0?`<span class="p-gol">${p.goles} ${iconoBalon()}</span>`:''}`;
};

renderPartido=function(p) {
  const propio=clubesArchivo.argentinosjuniors, rival=clubArchivo(p.rival);
  const partes=String(p.res||'—-—').split('-');
  const esLocal=p.cond==='Local';
  const goles=Array.isArray(p.goles)?p.goles:(p.detalleGoles||[]);
  return `<article class="match-sheet">
    <div class="match-kicker"><span>${escapar(p.ronda||p.torneo||'Archivo de partidos')}</span><time>${escapar(p.fecha)}</time></div>
    <div class="match-scoreboard">
      <div class="score-team solid-team" style="${estiloClub(propio)}">${escudoArchivo(propio)}<h3>Argentinos Juniors</h3><span>${esLocal?'Local':'Visitante'}</span></div>
      <div class="score-result"><span>RESULTADO FINAL</span><strong>${escapar(partes[0])}<i>:</i>${escapar(partes[1])}</strong><span>${{G:'Victoria del Bicho',E:'Empate',P:'Derrota del Bicho'}[p.pts]||''}</span></div>
      <div class="score-team solid-team" style="${estiloClub(rival)}">${escudoArchivo(rival)}<h3>${escapar(rival.nombre)}</h3><span>${esLocal?'Visitante':'Local'}</span></div>
    </div>
    ${goles.length?`<div class="match-goals">${goleadoresPartido(goles,true,propio)}<span class="goal-symbol">${iconoBalon()}</span>${goleadoresPartido(goles,false,rival)}</div>`:''}

    <div class="lineup-heading"><h3>Formaciones</h3><span>Los once del inicio</span></div>
    <div class="match-lineups">${columnaEquipo(propio,p.once||[],p.dt,p.cambios||[],esLocal?'Local':'Visitante')}${columnaEquipo(rival,p.onceRival||[],p.dtRival,p.cambiosRival||[],esLocal?'Visitante':'Local')}</div>
    <div class="match-meta">${p.cancha?`<div><span>ESTADIO</span><strong>${escapar(p.cancha)}</strong></div>`:''}${p.arbitro?`<div><span>ÁRBITRO</span><strong>${escapar(p.arbitro)}</strong></div>`:''}${p.rol?`<div><span>DIEGO</span><strong>${escapar(p.rol)}${p.goles>0?` · ${p.goles} ${p.goles===1?'gol':'goles'}`:''}</strong></div>`:''}</div>
    <p class="match-provenance">Formaciones y minutos según las planillas del archivo.${p.rol?' El 10 identifica a Diego; los demás números indican el orden de la lista.':''}</p>
    ${p.revision?`<details class="match-revision"><summary>Nota del archivo · Datos revisados</summary><p>${escapar(p.revision.nota)} <a href="${escapar(p.revision.fuente)}" target="_blank" rel="noopener">Consultar fuente</a></p></details>`:''}
  </article>`;
};
