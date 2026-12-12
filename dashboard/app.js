'use strict';
const data=JSON.parse(document.querySelector('#dashboard-data').textContent);
const $=id=>document.getElementById(id);
const fmt=(v,d=1)=>Number(v).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
const esc=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const all=data.counties;
for(const row of all){const option=document.createElement('option');option.value=row.county_fips;option.textContent=row.county_name;$('county').append(option);}
$('mode').textContent=data.provenance.mode==='synthetic-demo'?'Synthetic data demonstration':'User-supplied data';
$('warning').textContent=data.provenance.warning;
$('vintage').textContent=data.provenance.mode==='synthetic-demo'?'96 simulated tracts · deterministic seed 42':data.provenance.sources.map(s=>`${s.file}: ${s.year}`).join(' | ');
$('quality').textContent=`${data.quality.tracts} validated tracts; ${data.quality.counties} joined counties; ${data.quality.duplicate_tracts} duplicate tracts; ${data.quality.missing_county_joins} missing county joins. Invalid values cause the pipeline to stop.`;
function visible(){return $('county').value==='all'?all:all.filter(r=>r.county_fips===$('county').value);}
function render(){
 const rows=visible(),code=$('county').value,key=$('metric').value;
 const n=rows.reduce((s,r)=>s+r.n_tracts,0),pop=rows.reduce((s,r)=>s+r.population,0);
 const lila=rows.reduce((s,r)=>s+r.lila_tract_pct*r.n_tracts,0)/n;
 const exposed=rows.reduce((s,r)=>s+r.population_in_lila_tracts_pct*r.population,0)/pop;
 $('status').textContent=`Showing ${rows.length} ${rows.length===1?'county':'counties'}. ${data.provenance.mode==='synthetic-demo'?'All displayed values are synthetic.':''}`;
 const stats=[['Tracts in selection',fmt(n,0)],['Population in selection',fmt(pop,0)],['Low-income, low-access tracts',fmt(lila)+'%'],['Population living in LILA tracts',fmt(exposed)+'%']];
 $('stats').innerHTML=stats.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
 $('ranking-title').textContent=$('metric').selectedOptions[0].textContent;
 $('metric-note').textContent='All counties remain visible for comparison. The selected county is highlighted and named in the summary and data table.';
 $('bars').innerHTML=[...all].sort((a,b)=>b[key]-a[key]).map(r=>`<div class="bar-row ${r.county_fips===code?'selected':''}"><span>${esc(r.county_name)}${r.county_fips===code?' *':''}</span><div class="bar-track"><div class="bar-fill" style="width:${r[key]}%"></div></div><span class="bar-value">${fmt(r[key])}%</span></div>`).join('');
 let chart='<title id="scatter-title">Income and low-income, low-access tracts</title><desc id="scatter-desc">County comparison. Selected county is orange with a dark outline. Exact values are in the table.</desc>';
 for(const tick of [0,25,50,75,100]){const y=280-tick*2.3;chart+=`<line x1="60" x2="530" y1="${y}" y2="${y}" stroke="#d5e0d9"/><text x="48" y="${y+4}" text-anchor="end" class="axis-label">${tick}%</text>`;}
 const max=Math.ceil(Math.max(...all.map(r=>r.population_weighted_mean_tract_income))/20000)*20000;
 for(let tick=0;tick<=max;tick+=20000){const x=60+tick/max*470;chart+=`<text x="${x}" y="301" text-anchor="middle" class="axis-label">$${tick/1000}k</text>`;}
 for(const r of all){const x=60+r.population_weighted_mean_tract_income/max*470,y=280-r.lila_tract_pct*2.3;chart+=`<circle cx="${x}" cy="${y}" r="${r.county_fips===code?9:6}" class="point ${r.county_fips===code?'selected':''}"><title>${esc(r.county_name)}: $${fmt(r.population_weighted_mean_tract_income,0)}, ${fmt(r.lila_tract_pct)}% LILA tracts</title></circle>`;}
 chart+='<text x="285" y="337" text-anchor="middle" class="axis-label">Population-weighted mean tract income</text><text x="60" y="24" class="axis-label">Low-income, low-access tracts (%)</text>';
 $('scatter').innerHTML=chart;
 $('selection-note').textContent=code==='all'?'Choose a county to highlight its position.':`Selected: ${rows[0].county_name}. Highlighted in orange and outlined.`;
 $('table-caption').textContent=`${code==='all'?'All legacy counties':rows[0].county_name} — ${data.provenance.mode}`;
 $('table-body').innerHTML=rows.map(r=>`<tr><th scope="row">${esc(r.county_name)}</th><td>${r.n_tracts}</td><td>${fmt(r.lila_tract_pct)}</td><td>${fmt(r.population_in_lila_tracts_pct)}</td><td>${fmt(r.population_weighted_mean_tract_income,0)}</td><td>${fmt(r.food_insecurity_rate)}</td><td>${fmt(r.pct_no_vehicle)}</td></tr>`).join('');
 $('groups').innerHTML=data.income_groups.map(g=>`<div class="bar-row"><span>${esc(g.income_group)}</span><div class="bar-track"><div class="bar-fill" style="width:${g.lila_tract_pct??0}%"></div></div><span class="bar-value">${g.lila_tract_pct===null?'N/A':fmt(g.lila_tract_pct)+'%'}</span></div><p>${g.n_tracts} tracts across all counties. Income groups do not change with the county selection.</p>`).join('');
}
$('filters').addEventListener('submit',e=>e.preventDefault());
$('county').addEventListener('change',render);$('metric').addEventListener('change',render);
$('reset-filters').addEventListener('click',()=>{$('filters').reset();render();});
$('download').addEventListener('click',()=>{
 const rows=visible(),keys=Object.keys(rows[0]);
 const quote=v=>'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
 const csv=[['data_mode',...keys],...rows.map(r=>[data.provenance.mode,...keys.map(k=>r[k])])].map(r=>r.map(quote).join(',')).join('\r\n');
 const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
 const link=document.createElement('a');link.href=url;link.download=`food-access-${data.provenance.mode}.csv`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
render();
