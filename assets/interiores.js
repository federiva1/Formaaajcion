/* Presentación del archivo histórico y controles compartidos. */
const archivoVistas = new Map();
const escapar = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fuenteCampana = id => ({metropolitano_1984:'https://www.rsssf.org/tablesa/arg-champdet-1980-1989.html',nacional_1985:'https://www.rsssf.org/tablesa/arg-champdet-1980-1989.html',libertadores_1985:'https://www.rsssf.org/sacups/copa85.html',interamericana_1986:'https://www.rsssf.org/tablesi/intam85.html',clausura_2010:'https://www.rsssf.org/tablesa/arg2010.html'}[id]);

function metricas(items) {
  return `<div class="archive-metrics">${items.map(([valor,texto]) => `<div class="archive-metric"><strong>${escapar(valor)}</strong><span>${escapar(texto)}</span></div>`).join('')}</div>`;
}

function ranking(rows, field, label, limite=6) {
  const max = Math.max(1,...rows.map(r => r[field]));
  return rows.slice(0,limite).map(r => `<div class="archive-rank"><span>${escapar(r.nombre)}</span><b>${r[field]} ${label}</b><meter min="0" max="${max}" value="${r[field]}" aria-label="${escapar(r.nombre)}: ${r[field]} ${label}"></meter></div>`).join('');
}

function paneles(id, panels) {
  return `<nav class="archive-tabs" role="tablist" aria-label="Explorar archivo">${panels.map(([key,label],i)=>`<button type="button" role="tab" id="${id}-tab-${key}" aria-controls="${id}-${key}" aria-selected="${i===0}" tabindex="${i===0?0:-1}" data-tab="${key}">${label}</button>`).join('')}</nav>` + panels.map(([key,label,content],i)=>`<section role="tabpanel" class="archive-panel" id="${id}-${key}" aria-labelledby="${id}-tab-${key}" ${i?'hidden':''}>${content}</section>`).join('');
}

function filtros(id, diego, total) {
  return `<div class="archive-filters"><label>Buscar rival<input type="search" data-filter="rival" placeholder="Nombre del equipo"></label><label>Resultado<select data-filter="resultado"><option value="">Todos</option><option value="G">Victorias</option><option value="E">Empates</option><option value="P">Derrotas</option></select></label>${diego?'<label>Goles de Diego<select data-filter="goles"><option value="">Todos los partidos</option><option value="si">Con goles</option></select></label>':''}</div><p class="archive-count" aria-live="polite" id="${id}-count">${total} partidos · Marcadores con los goles de Argentinos primero.</p>`;
}

function galeria(fotos, titulo) {
  if (!fotos.length) return '';
  return `<div class="archive-gallery">${fotos.map((foto,i)=>{ const f=typeof foto==='string'?{src:foto,caption:`${titulo} · Archivo fotográfico ${i+1}`}:foto; return `<figure><button data-foto="${escapar(f.src)}" aria-label="Ampliar: ${escapar(f.caption)}"><img src="${escapar(f.src)}" alt="${escapar(f.caption)}" loading="lazy"></button><figcaption>${escapar(f.caption)}${f.fuente?`<a class="photo-credit" href="${escapar(f.fuente)}" target="_blank" rel="noopener">${escapar(f.credito || 'Crédito y procedencia')}</a>`:''}</figcaption></figure>`;}).join('')}</div>`;
}

function ordenarPlantel(rows, posiciones, campo='posicion') {
  const orden={Arqueros:0,Defensores:1,Volantes:2,Delanteros:3};
  return [...rows].sort((a,b)=>(campo==='posicion'?(orden[posiciones?.[a.nombre]]??4)-(orden[posiciones?.[b.nombre]]??4):campo==='nombre'?0:b[campo]-a[campo])||a.nombre.localeCompare(b.nombre,'es'));
}

function tablaPlantel(rows, posiciones, filtro='') {
  const roles={Arqueros:['arquero','Arquero'],Defensores:['defensor','Defensor'],Volantes:['volante','Volante'],Delanteros:['delantero','Delantero']};
  const jugadores=rows.filter(p=>!filtro||posiciones?.[p.nombre]===filtro);
  return `<div class="archive-table-wrap squad-list"><table class="archive-table"><thead><tr><th scope="col">Jugador · Posición</th><th scope="col"><span class="label-wide">Titularidades</span><abbr class="label-compact" title="Partidos como titular">Tit.</abbr></th><th scope="col">Goles</th></tr></thead><tbody>${jugadores.map(p=>{
    const rol=roles[posiciones?.[p.nombre]]||['pendiente','Por confirmar'];
    return `<tr><th scope="row"><div class="squad-player"><span>${escapar(p.nombre)}</span><span class="position-badge ${rol[0]}">${rol[1]}</span></div></th><td>${p.pj}</td><td>${p.goles}</td></tr>`;
  }).join('')}</tbody></table>${jugadores.length?'':'<p class="archive-note">No hay jugadores en esta posición.</p>'}</div>`;
}

function tarjetaConsagracion(t, f={}) {
  const p=t.partidos.at(-1), propio=clubesArchivo.argentinosjuniors, rival=clubArchivo(p.rival);
  const marcador=p.res.split('-');
  const esCopa=['nacional_1985','libertadores_1985','interamericana_1986'].includes(t.id);
  const goles=f.goles||[true,false].map(ours=>(p.goles||[]).filter(g=>g.nuestro===ours).map(g=>g.autor).join(' · '));
  return `<div class="archive-block final-card"><div class="final-heading"><h3>${esCopa?'La final':'La consagración'}</h3><span>${escapar(p.fecha)}</span></div><div class="final-score"><div>${escudoArchivo(propio)}<strong>Argentinos Juniors</strong></div><div class="final-result"><b>${escapar(marcador[0])} <i>–</i> ${escapar(marcador[1])}</b>${f.penales?`<span>Penales (${escapar(f.penales)})</span>`:''}</div><div>${escudoArchivo(rival)}<strong>${escapar(rival.nombre)}</strong></div></div><div class="final-goals"><span>${escapar(goles[0])}</span><span>${escapar(goles[1])}</span></div><p class="final-venue">${escapar(f.estadio||p.cancha)}${f.ciudad?`<br><span>${escapar(f.ciudad)}</span>`:''}</p><div class="final-champion">${t.id==='libertadores_1985'?'Argentinos, campeón de América':'Argentinos Juniors, campeón'}<span>${f.penales?'Victoria por penales después del 1–1 en 120 minutos':escapar(t.nombre+' · '+t.anio)}</span></div></div>`;
}

function fuentes(id) {
  const report = window.AUDITORIA_HISTORIA;
  const rows = id==='maradona' ? report?.maradona_partidos : report?.campanas[id];
  const changes = (rows || []).filter(p=>p.estado==='diferencia');
  const data = [...archivoVistas.values()].find(v => (v.diego ? 'maradona' : v.data.id)===id)?.data;
  const revisiones = (data?.partidos || []).filter(p=>p.revision);
  const diferenciasGoles = id==='maradona' ? (report?.maradona_goles || []).filter(p=>p.estado==='diferencia') : [];
  const notas = (report?.observaciones || []).filter(n => id==='maradona' ? /^(Quilmes|Maradona:)/.test(n) : id==='metropolitano_1984' ? n.startsWith('Metropolitano') : id==='nacional_1985' ? n.startsWith('Los 29') : id==='clausura_2010' ? n.startsWith('Newells') : false);
  const link = id==='maradona' ? 'https://argentinosjuniors.com.ar/diegomaradona/' : fuenteCampana(id);
  return `<div class="archive-block"><h3>Fuentes y revisión</h3><p class="archive-note">Contraste realizado el 25 de noviembre de 2026. Se compararon los rivales, marcadores y fechas con RSSSF. Las alineaciones, árbitros y cambios proceden de las planillas originales y todavía requieren contraste independiente.</p><p><a href="${link}" target="_blank" rel="noopener">${id==='maradona'?'Registro oficial de Argentinos Juniors':'Consultar la campaña en RSSSF'}</a></p>${changes.length?`<details><summary>${changes.length} partidos con diferencias por revisar</summary><div class="archive-table-wrap"><table class="archive-table"><thead><tr><th>Partido</th><th>Dato</th><th>Planilla</th><th>RSSSF</th></tr></thead><tbody>${changes.map(p=>Object.entries(p.diferencias).map(([key,v])=>`<tr><td>${escapar(p.fecha)} · ${escapar(p.rival)}</td><td>${escapar(key)}</td><td>${escapar(v.local)}</td><td>${escapar(v.fuente)}</td></tr>`).join('')).join('')}</tbody></table></div></details>`:''}${diferenciasGoles.length?`<details><summary>Fechas que difieren en el registro de goles de RSSSF (${diferenciasGoles.length})</summary>${diferenciasGoles.map(p=>`<p class="archive-note">${escapar(p.rival)}: ${escapar(p.fecha)} en la planilla; ${escapar(p.diferencias.fecha?.fuente)} en el listado de goles. Se conserva la fecha de la planilla hasta resolver la discrepancia.</p>`).join('')}</details>`:''}${revisiones.length?`<details><summary>${revisiones.length} partidos con correcciones documentadas</summary>${revisiones.map(p=>`<p class="archive-note"><strong>${escapar(p.fecha)} · ${escapar(p.rival)}</strong><br>${escapar(p.revision.nota)} <a href="${escapar(p.revision.fuente)}" target="_blank" rel="noopener">Fuente</a></p>`).join('')}</details>`:''}${notas.map(n=>`<p class="archive-note">${escapar(n)}</p>`).join('')}<p class="archive-note">Las diferencias entre una fecha de inicio y una reanudación también se conservan en esta revisión. Una coincidencia de resultado no certifica todos los campos de la ficha.</p></div>`;
}

renderTitulo = function(t) {
  archivoVistas.set('titulo', {data:t, diego:false});
  document.getElementById('titulo').style.setProperty('--archive-trophy', `url("${new URL(`assets/trofeos/${t.trofeo}-fiel.png`, document.baseURI).href}")`);
  document.getElementById('titulo').classList.add('real-trophy');
  const editorial=window.EDITORIAL_HISTORIA?.[t.id] || {};
  const r=t.resumen || {};
  const fotos=editorial.fotos || t.fotos || [];
  const portada=typeof fotos[0]==='string'?{src:fotos[0],caption:`${t.torneo} · ${t.anio}`}:(fotos[0]||{});
  const ps=t.partidos || [];
  const d=t.destacado || {};
  const resumen=`<div class="archive-grid">${tarjetaConsagracion(t,editorial.final)}<div class="archive-block campaign-numbers"><h3>La campaña en números</h3>${metricas([[r.g||0,'Victorias'],[r.e||0,'Empates'],[r.p||0,'Derrotas']])}</div></div><div class="archive-grid"><div class="archive-block"><h3>Goleadores del equipo</h3>${ranking(t.goleadores||[],'goles','G')}<p class="archive-note">Recuento de las incidencias disponibles. ${t.enContra||0} ${t.enContra===1?'gol en contra del rival':'goles en contra del rival'}. Atribuciones pendientes de contraste completo.</p></div><div class="archive-block"><h3>Más veces desde el inicio</h3>${ranking(t.plantel||[],'pj','tit.')}<p class="archive-note">Se cuentan los once iniciales de las planillas. Las entradas desde el banco no están incluidas.</p></div></div>`;
  const panels=[['resumen','La campaña',resumen],['partidos',`Partidos (${ps.length})`,filtros('tit',false,ps.length)+`<div id="tit-acc">${renderAcordeon(agruparPorFase(ps,t.torneo))}</div>`],['plantel','El plantel',`<div class="squad-intro"><h3>El equipo campeón</h3><p class="archive-note">Titularidades y goles de las planillas de esta campaña. Las entradas desde el banco no están incluidas.</p>${editorial.posiciones?`<div class="squad-toolbar"><label>Posición<select data-squad-position><option value="">Todas las posiciones</option>${['Arqueros','Defensores','Volantes','Delanteros'].map(g=>`<option>${g}</option>`).join('')}</select></label><label>Ordenar por<select data-squad-sort><option value="posicion">Posición en la cancha</option><option value="pj">Más titularidades</option><option value="goles">Más goles</option><option value="nombre">Nombre A–Z</option></select></label></div>`:''}</div><div data-plantel>${tablaPlantel(ordenarPlantel(t.plantel||[],editorial.posiciones),editorial.posiciones)}</div><div class="archive-block"><h3>Todos los goleadores</h3>${ranking(t.goleadores||[],'goles','G',Infinity)}</div>`],['fotos','Fotografías',galeria(fotos,`${t.nombre} ${t.anio}`)]];
  return `<div class="archive-cover"><div class="archive-hero"><div class="archive-intro"><span class="archive-kicker">Archivo de campeones · ${escapar(t.anio)}</span><h2>${escapar(t.nombre)}</h2><p>Dirección técnica<br><strong>${escapar(t.dt)}</strong></p></div>${fotos.length?`<figure class="archive-photo"><button data-foto="${escapar(portada.src)}" aria-label="Ampliar foto del equipo campeón"><img src="${escapar(portada.src)}" alt="${escapar(portada.caption)}"></button><figcaption>${escapar(portada.caption)}</figcaption></figure>`:''}</div>${metricas([[r.pj||ps.length,'Partidos'],[r.g ?? '—','Victorias'],[r.gf ?? '—','Goles a favor'],[r.gc ?? '—','Goles recibidos']])}</div>${paneles('tit',panels)}`;
};

renderMaradona = function(d) {
  archivoVistas.set('maradona',{data:d,diego:true});
  const ps=d.partidos||[];
  const total=d.golesTotal ?? ps.reduce((sum,p)=>sum+Number(p.goles||0),0);
  const temporadas=`<div class="archive-block"><h3>Temporada por temporada</h3><p class="archive-note">Seleccioná una temporada para recorrer sus partidos.</p><div class="archive-table-wrap"><table class="archive-table"><thead><tr><th>Temporada</th><th>Partidos</th><th>Goles</th><th>Goles / partido</th></tr></thead><tbody>${(d.temporadas||[]).map(t=>`<tr><td><button data-temporada="${t.anio}">${t.anio}</button></td><td>${t.partidos}</td><td><strong>${t.goles}</strong></td><td>${(t.goles/t.partidos).toFixed(2)}</td></tr>`).join('')}</tbody></table></div></div>`;
  const resumen=`<div class="archive-grid"><div class="archive-block"><h3>Todo empezó en La Paternal</h3><p>El 20 de octubre de 1976, con 15 años, Diego debutó ante Talleres. Este archivo recorre sus 166 partidos oficiales con Argentinos y los 116 goles reconocidos por el club.</p><p class="archive-note">${escapar(d.nota)}</p></div><div class="archive-block"><h3>Sus tardes de gol</h3>${metricas([[ps.filter(p=>p.goles>0).length,'Partidos con goles'],[Math.max(...ps.map(p=>p.goles)),'Máximo en un partido'],[ps.filter(p=>p.goles===2).length,'Dobletes'],[ps.filter(p=>p.goles>=3).length,'Tres goles o más']])}</div></div>${temporadas}`;
  return `<div class="archive-hero"><div class="archive-intro"><span class="archive-kicker">El origen de la leyenda · 1976–1980</span><h2>Diego Armando<br>Maradona</h2><p>La historia del 10, partido a partido.</p></div><div class="diego-number" aria-hidden="true">10</div></div>${metricas([[ps.length,'Partidos oficiales'],[total,'Goles reconocidos por el club'],[(total/ps.length).toFixed(2),'Goles por partido'],['15 años','Edad en el debut']])}${paneles('md',[['resumen','Su historia',resumen],['partidos',`Partidos (${ps.length})`,filtros('md',true,ps.length)+`<div id="md-acc">${renderAcordeon(agruparPorAnio(ps))}</div>`],['fuentes','Fuentes y revisiones',fuentes('maradona')+`<p class="archive-note"><a href="https://www.rsssf.org/players/maradonadata.html" target="_blank" rel="noopener">Detalle de goles de RSSSF</a> · <a href="https://chile.as.com/chile/2020/11/26/futbol/1606404192_400012.html" target="_blank" rel="noopener">La disputa de autoría ante Chacarita</a></p>`]])}`;
};

const renderPartidoOriginal=renderPartido;
renderPartido=function(p) {
  const revision=p.revision;
  return renderPartidoOriginal(p)+(revision?`<p class="archive-note">${escapar(revision.nota)} <a href="${escapar(revision.fuente)}" target="_blank" rel="noopener">Ver fuente de la revisión</a>. La planilla escaneada conserva el registro original.</p>`:'');
};

function seleccionarPanel(overlay,key) {
  overlay.querySelectorAll('[data-tab]').forEach(b=>{
    const selected=b.dataset.tab===key;
    b.setAttribute('aria-selected',String(selected));
    b.tabIndex=selected?0:-1;
    document.getElementById(b.getAttribute('aria-controls')).hidden=!selected;
  });
}

function filtrarPartidos(overlay) {
  const vista=archivoVistas.get(overlay.id);
  const buscar=overlay.querySelector('[data-filter=rival]').value.toLocaleLowerCase('es');
  const resultado=overlay.querySelector('[data-filter=resultado]').value;
  const goles=overlay.querySelector('[data-filter=goles]')?.value;
  const ps=vista.data.partidos.filter(p=>p.rival.toLocaleLowerCase('es').includes(buscar)&&(!resultado||p.pts===resultado)&&(!goles||p.goles>0));
  const prefix=vista.diego?'md':'tit';
  const grupos=vista.diego?agruparPorAnio(ps):agruparPorFase(ps,vista.data.torneo);
  const acc=overlay.querySelector(`#${prefix}-acc`);
  acc.innerHTML=ps.length?renderAcordeon(grupos):'<p class="archive-note">No hay partidos que coincidan con la búsqueda.</p>';
  activarAcordeon(acc,grupos);
  overlay.querySelector(`#${prefix}-count`).textContent=`${ps.length} de ${vista.data.partidos.length} partidos`;
}

document.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if(!button) return;
  const overlay=button.closest('.overlay');
  if(button.dataset.foto) verFicha(button.dataset.foto);
  if(!overlay) return;
  if(button.dataset.tab) seleccionarPanel(overlay,button.dataset.tab);
  if(button.dataset.sort) {
    const rows=[...archivoVistas.get(overlay.id).data.plantel];
    rows.sort((a,b)=>b[button.dataset.sort]-a[button.dataset.sort]||a.nombre.localeCompare(b.nombre));
    overlay.querySelector('[data-plantel]').innerHTML=tablaPlantel(rows);
  }
  if(button.dataset.temporada) {
    overlay.querySelectorAll('[data-filter]').forEach(f=>f.value='');
    filtrarPartidos(overlay);
    seleccionarPanel(overlay,'partidos');
    const grupos=overlay.querySelectorAll('.acc-grupo');
    grupos.forEach(g=>g.open=g.querySelector('summary').textContent.startsWith(button.dataset.temporada));
    Array.from(grupos).find(g=>g.open)?.scrollIntoView({block:'start'});
  }
});
document.addEventListener('input',event=>{
  if(event.target.matches('[data-filter]')) filtrarPartidos(event.target.closest('.overlay'));
});
document.addEventListener('change',event=>{
  if(!event.target.matches('[data-squad-position],[data-squad-sort]')) return;
  const overlay=event.target.closest('.overlay'), data=archivoVistas.get(overlay.id).data;
  const field=overlay.querySelector('[data-squad-sort]').value;
  const position=overlay.querySelector('[data-squad-position]').value;
  const rows=ordenarPlantel(data.plantel,window.EDITORIAL_HISTORIA[data.id].posiciones,field);
  overlay.querySelector('[data-plantel]').innerHTML=tablaPlantel(rows,window.EDITORIAL_HISTORIA[data.id].posiciones,position);
});
document.addEventListener('keydown',event=>{
  if(!event.target.matches('[role=tab]')) return;
  const tabs=Array.from(event.target.parentElement.children);
  let index=tabs.indexOf(event.target);
  if(event.key==='ArrowRight') index=(index+1)%tabs.length;
  else if(event.key==='ArrowLeft') index=(index-1+tabs.length)%tabs.length;
  else return;
  event.preventDefault();
  tabs[index].click();
  tabs[index].focus();
});

// Les damos semántica y acceso por teclado a los accesos existentes del portal.
document.querySelectorAll('.hub-card').forEach(card=>{
  card.setAttribute('role','button');
  card.tabIndex=card.classList.contains('soon')?-1:0;
  if(card.classList.contains('soon')) card.setAttribute('aria-disabled','true');
  card.addEventListener('keydown',event=>{
    if(event.key==='Enter'||event.key===' ') {event.preventDefault();card.click();}
  });
});
