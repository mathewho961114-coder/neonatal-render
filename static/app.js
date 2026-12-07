"use strict";
const $ = id => document.getElementById(id);
let dataset, expanded = false;
const fmt = n => n == null ? "—" : Number(n).toFixed(2);
const range = r => r.lower == null || r.upper == null ? "未提供" : `${fmt(r.lower)}–${fmt(r.upper)}`;
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function chart(rows) {
  const svg = $("chart");
  if (!rows.length) { svg.innerHTML = '<text x="25" y="50">此期間無資料</text>'; return; }
  const left=46,right=700,top=16,bottom=230, max=Math.max(14, ...rows.map(r => r.value))*1.1;
  const minYear=rows[0].year,maxYear=rows[rows.length-1].year;
  const x=y=>left+(y-minYear)/(maxYear-minYear||1)*(right-left), y=v=>bottom-v/max*(bottom-top);
  let parts=[];
  for(let i=0;i<=4;i++){ const value=max*i/4, yy=y(value); parts.push(`<line x1="${left}" y1="${yy}" x2="${right}" y2="${yy}" stroke="#e8eeea"/><text x="${left-10}" y="${yy+4}" text-anchor="end" fill="#94a49c" font-size="11">${value.toFixed(0)}</text>`); }
  const target=y(12); parts.push(`<line x1="${left}" y1="${target}" x2="${right}" y2="${target}" stroke="#9eb7a3" stroke-width="1.5" stroke-dasharray="6 5"/>`);
  const points=rows.map(r=>`${x(r.year)},${y(r.value)}`).join(" ");
  parts.push(`<polygon points="${left},${bottom} ${points} ${x(maxYear)},${bottom}" fill="#eaf4ed"/><polyline points="${points}" fill="none" stroke="#1c7a6b" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`);
  [0,Math.floor((rows.length-1)/2),rows.length-1].forEach(i=>{let r=rows[i];parts.push(`<circle cx="${x(r.year)}" cy="${y(r.value)}" r="3.5" fill="white" stroke="#1c7a6b" stroke-width="2"/><text x="${x(r.year)}" y="${bottom+22}" text-anchor="middle" fill="#879a91" font-size="11">${r.year}</text>`);});
  svg.innerHTML=parts.join("");
}
function render(){
  const code=$("country").value, year=Number($("year").value), name=dataset.countries[code];
  const all=dataset.observations.filter(r=>r.country===code).sort((a,b)=>a.year-b.year);
  const selected=all.find(r=>r.year===year);
  $("selected-label").textContent=`${name} · ${year} 年`;
  $("rate").textContent=selected?fmt(selected.value):"—";
  $("interval").textContent=selected?`估計區間 ${range(selected)}`:"所選年份沒有資料";
  $("trend-caption").textContent=`${name} · 顯示 2000 年以後資料（如有）`;
  chart(all.filter(r=>r.year>=2000));
  $("table-year").textContent=year+" 年";
  const rows=dataset.observations.filter(r=>r.year===year).sort((a,b)=>a.value-b.value);
  $("comparison-body").innerHTML=Object.entries(dataset.countries).filter(([c])=>!rows.some(r=>r.country===c)).map(([c])=>({country:c,value:null})).reduce((a,r)=>a.concat(r),rows).map(r=>`<tr class="${r.country===code?'selected-row':''}"><td>${esc(dataset.countries[r.country])}</td><td>${fmt(r.value)}</td><td>${r.value==null?'無資料':range(r)}</td></tr>`).join("");
  const recent=[...all].reverse();
  $("history-body").innerHTML=(expanded?recent:recent.slice(0,5)).map(r=>`<tr><td>${r.year}</td><td>${fmt(r.value)} / 1,000</td><td>${range(r)}</td><td>WHO GHO</td></tr>`).join("");
  $("toggle-history").textContent=expanded?"收合年份　−":"展開全部年份　＋";
  $("toggle-history").setAttribute("aria-expanded",String(expanded));
}
function download(){
  const year=Number($("year").value), rows=dataset.observations.filter(r=>r.year===year);
  const csv=[["國家代碼","國家","年份","死亡率（每千活產）","下限","上限","資料來源","擷取時間"],...rows.map(r=>[r.country,dataset.countries[r.country],r.year,r.value,r.lower??"",r.upper??"",dataset.source_url,dataset.retrieved_at])].map(row=>row.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(",")).join("\r\n");
  const url=URL.createObjectURL(new Blob(["\ufeff"+csv],{type:"text/csv;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download=`who-neonatal-${year}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
async function init(){
  try{
    const response=await fetch('/api/data');if(!response.ok)throw new Error('無法取得 WHO 資料快照，請確認伺服器及資料檔案。');
    dataset=await response.json();
    const countries=Object.entries(dataset.countries);
    $("country").innerHTML=countries.map(([code,name])=>`<option value="${esc(code)}">${esc(name)}</option>`).join("");
    const years=[...new Set(dataset.observations.map(r=>r.year))].sort((a,b)=>b-a);
    if(!years.length)throw new Error('資料快照沒有可用觀測值。');
    $("year").innerHTML=years.map(y=>`<option value="${y}">${y} 年</option>`).join("");
    $("updated").textContent=`WHO 資料擷取：${dataset.retrieved_at.slice(0,10)}（UTC）`;
    $("country").addEventListener('change',render);$("year").addEventListener('change',render);$("download").addEventListener('click',download);$("toggle-history").addEventListener('click',()=>{expanded=!expanded;render();});render();
  }catch(error){$("error").textContent=error.message;$("error").hidden=false;$("updated").textContent="資料載入失敗";}
}
init();
