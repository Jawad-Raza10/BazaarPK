'use strict';
const $=s=>document.querySelector(s), D=DATA, dates=D.dates, last=dates.length-1;
const ids=[23,22,21,1,2,24,13,8,11,7,17,16];
const food=id=>D.items[id][0], unit=id=>D.items[id][1], ur=id=>D.items[id][5];
const paths={pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 0-6 0 3 3 0 0 0 6 0Z',date:'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 3v4M17 3v4M3 10h18M8 15h3',home:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',line:'M3 17l6-6 4 4 8-10M15 5h6v6',book:'M6 3h12q2 0 2 2v16H6q-2 0-2-2V5q0-2 2-2ZM4 17h16M9 8h6M9 12h4',basket:'M3 10h18l-3 10H6zM7 10l4-7M17 10l-4-7M10 14v3M14 14v3',down:'M12 3v13M7 11l5 5 5-5M4 16v5h16v-5',plus:'M4 12h16M12 4v16'};
const ico=(k,w=18)=>`<svg aria-hidden="true" width="${w}" height="${w}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="${paths[k]}"/></svg>`;
const esc=s=>String(s).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const loadLocal=(k,alt)=>{try{return JSON.parse(localStorage.getItem('bazaarPK-'+k))??alt}catch{return alt}};
let page='home', city='Islamabad', id=23, index=last, span=12, query='';
let cart=loadLocal('basket',{}), notes=loadLocal('notes',[]);
function save(k,v){try{localStorage.setItem('bazaarPK-'+k,JSON.stringify(v));return true}catch{return false}}
const num=v=>v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}), rs=v=>'Rs '+num(v);
const fmt=(s,y=true)=>new Date(s+'T00:00:00Z').toLocaleDateString('en-GB',{timeZone:'UTC',day:'numeric',month:'short',...(y?{year:'numeric'}:{})});
const future=new Date(Date.parse(dates[last])+604800000).toISOString().slice(0,10);
const rec=(c=city,p=id,i=index)=>D.history[c][p][i];
const price=(c=city,p=id,i=index)=>rec(c,p,i)[0];
const gap=(i,j)=>(Date.parse(dates[i])-Date.parse(dates[j]))/86400000;
const pct=(a,b)=>100*(a-b)/b;
const change=v=>v==null?'<small>Unavailable</small>':`<span class="delta ${v>0?'up':v<0?'down':''}">${v>0?'↑ ':v<0?'↓ ':''}${Math.abs(v).toFixed(1)}%</span>`;
const diff=(p=id)=>index&&gap(index,index-1)===7?pct(price(city,p),price(city,p,index-1)):null;
const select=(key,label,options,cur,icon='')=>`<label class="sel">${icon?ico(icon):''}<select aria-label="${label}" id="${key}">${options.map(([k,v])=>`<option value="${k}" ${k===cur?'selected':''}>${v}</option>`).join('')}</select></label>`;
const cities=()=>select('city','City',D.cities.map(c=>[c,c]),city,'pin');
const products=()=>select('food','Food item',ids.map(p=>[p,food(p)]),id);
const week=()=>select('date','Price date',dates.map((d,i)=>[i,fmt(d)]).reverse(),index,'date');
const btn=(t,a,cls='')=>`<button ${a} class="${cls}">${t}</button>`;
const table=(h,b)=>`<div class="tablewrap"><table><thead><tr>${h.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${b}</tbody></table></div>`;
const go=(k,t,cls='')=>btn(t,`data-page="${k}"`,cls);
let tmr;
function say(s){clearTimeout(tmr);$('#toast').textContent=s;tmr=setTimeout(()=>$('#toast').textContent='',3000)}
function badge(){$('#basket').innerHTML=ico('basket',20)+' My basket <b>'+Object.keys(cart).length+'</b>'}
function draw(){
 const box=$('.plot');if(!box)return;
 const w=box.clientWidth,h=box.clientHeight||193;
 const l=41, r=w-24, top=11, bot=h-31, ahead=index===last;
 const start=span?Math.max(0,index-span+1):0;
 const rows=dates.slice(start,index+1).map((d,i)=>({d,y:price(city,id,start+i)}));
 if(ahead)rows.push({d:future,y:forecast(D,city,id),est:true});
 const vals=rows.map(o=>o.y),mn=Math.min(...vals),mx=Math.max(...vals);
 const pad=Math.max(1,(mx-mn)*0.11),min=Math.max(0,Math.floor(mn-pad)),max=Math.ceil(mx+pad);
 const Y=y=>bot-(y-min)/(max-min)*(bot-top),X=d=>l+(Date.parse(d)-Date.parse(rows[0].d))/Math.max(1,Date.parse(rows.at(-1).d)-Date.parse(rows[0].d))*(r-l);
 const xy=rows.map(o=>[X(o.d),Y(o.y)]),line=xy.slice(0,ahead?-1:undefined),end=line.at(-1);
 let s=`<defs><linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stop-color="#24a979" stop-opacity=".22"/><stop offset="100%" stop-color="#24a979" stop-opacity=".01"/></linearGradient></defs>`;
 for(let i=0;i<5;i++){let v=min+i*(max-min)/4,y=Y(v);s+=`<path d="M${l},${y}H${r}" stroke="#dce8e2" stroke-dasharray="4 4"/><text x="${l-8}" y="${y+4}" text-anchor="end">${v.toFixed(max-min<5?1:0)}</text>`}
 let n=Math.min(w<450?4:6,rows.length);
 for(let i=0;i<n;i++){let j=Math.round((rows.length-1)*i/Math.max(1,n-1));s+=`<text x="${xy[j][0]}" y="${h-6}" text-anchor="middle">${fmt(rows[j].d,false)}</text>`}
 const lineD='M'+line.join(' L');
 s+=`<path d="${lineD} L${end[0]} ${bot} H${l} Z" fill="url(#fade)"/><path d="${lineD}" stroke="#087a5e" stroke-width="3" fill="none" stroke-linejoin="round"/>`;
 if(ahead)s+=`<path d="M${end} L${xy.at(-1)}" stroke="#d57519" stroke-dasharray="5 4" stroke-width="3"/>`;
 xy.forEach(([x,y],i)=>{let a=rows[i];s+=`<circle cx="${x}" cy="${y}" r="${i>=line.length-1?5:xy.length<17?3.5:2}" fill="${a.est?'#de7b21':'#068464'}" stroke="white" stroke-width="1.5"/>`});
 box.innerHTML=`<svg width="${w}" height="${h}" style="font-size:12px;fill:#506a60" role="img" aria-label="${food(id)} in ${city}, PKR per ${unit(id)}, from ${fmt(rows[0].d)} to ${fmt(rows.at(-1).d)}">${s}</svg><div class="tip" hidden></div>`;
 const tip=box.lastElementChild;
 box.onpointermove=e=>{
  const x=e.clientX-box.getBoundingClientRect().left;
  const j=xy.reduce((b,p,i)=>Math.abs(p[0]-x)<Math.abs(xy[b][0]-x)?i:b,0);
  tip.hidden=false;tip.style.left=Math.min(w-86,Math.max(86,xy[j][0]))+'px';tip.innerHTML=fmt(rows[j].d)+(rows[j].est?' · estimate':'')+'<br><b>'+rs(rows[j].y)+' / '+unit(id)+'</b>';
 };
 box.onpointerleave=()=>tip.hidden=true;
}
function trend(){
 return `<section class="card"><div class="row"><div class="inline"><h2>Price trend</h2>${products()}</div><div class="seg">${[12,24,0].map(s=>btn(s?s+'W':'All',`data-span="${s}" aria-pressed="${s===span}"`,span===s?'on':'')).join('')}</div></div>
 <div class="inline price"><span class="quote">${rs(price())} <small>/ ${unit(id)}</small></span>${change(diff())}<span class="dim">vs last week</span></div>
 <div class="dim">${city} · ${food(id)} <span lang="ur" dir="rtl">${ur(id)}</span> · ${D.items[id][4]}</div>
 <div class="plot"></div><div class="legend"><span><i></i>City average</span>${index===last?`<span><i class="est"></i>${fmt(future,false)} estimate <b>${rs(forecast(D,city,id))}</b></span>`:'<span>Historical view</span>'}</div></section>`;
}
function ranking(fn,title,sub,desc){
 const rows=D.cities.map(c=>[c,fn(c)]).sort((a,b)=>a[1]-b[1]),[low,high]=[rows[0],rows.at(-1)];
 return `<section class="card"><h2>${title}</h2><p class="dim sub">${sub}</p>${rows.map(([c,v])=>btn(`<span>${c}</span><span class="track"><i style="width:${100*v/high[1]}%"></i></span><span>${rs(v)}</span>`,`data-city="${c}" aria-label="View ${c}, ${rs(v)}"`,'rank '+(c===city?'active':''))).join('')}
 <div class="call">${high[1]===low[1]?'All five cities have the same average.':`<b>${rs(high[1]-low[1])}</b> between ${low[0]} and ${high[0]}.`} ${desc}</div></section>`;
}
function prices(){
 const match=ids.filter(p=>(food(p)+' '+ur(p)+' '+['','atta','chawal','','','','','murghi','doodh','','','anday','','tel','','','kela','daal','','','','aloo','pyaz','tamatar','cheeni'][p]).toLowerCase().includes(query.trim().toLowerCase()));
 return match.length?table(['Food item','Unit','Low','City average','High','Weekly change',index===last?fmt(future,false)+' estimate':'Previous release','Basket'],match.map(p=>{
 let [v,a,b]=rec(city,p);return `<tr><td>${btn(food(p),`data-item="${p}"`,'link')} <span lang="ur" dir="rtl">${ur(p)}</span><small>${D.items[p][4]}</small></td><td>${unit(p)}</td><td>${num(a)}</td><td><b>${num(v)}</b></td><td>${num(b)}</td><td>${change(diff(p))}</td><td>${index===last?num(forecast(D,city,p)):index?num(price(city,p,index-1)):'—'}</td><td>${btn(ico('plus',15)+' Add',`data-add="${p}" aria-label="Add ${food(p)}"`)}</td></tr>`}).join('')):'<p class="empty">No matching food. Try “atta” or “milk”.</p>';
}
function home(){return `<section class="hero"><img src="bazaar.png" alt=""><div class="tag">Pakistan market watch</div><h1>Weekly food prices</h1><p>Compare essentials across five cities and plan your grocery budget.</p><div class="controls">${cities()}${week()}</div></section>
<div class="grid">${trend()}${ranking(c=>price(c),'City comparison',food(id)+' · PKR per '+unit(id)+' · '+fmt(dates[index]),'Select a city to see its trend.')}</div>
<section class="card"><div class="row"><div><h2>${city} price list</h2><p class="dim">${fmt(dates[index])} · PKR per unit · <a target="_blank" rel="noopener" href="${D.sources[index]}">Original PBS report</a></p></div><div class="controls"><input type="search" id="find" placeholder="Find an item" aria-label="Find an item" value="${esc(query)}">${btn(ico('down')+' Export CSV','data-export="prices"')}</div></div><div id="list">${prices()}</div><p class="dim space">City averages can differ from shop prices. Flour and oil use per-unit equivalents of a 20 kg bag and a 5 L tin. Estimates use the linear model.</p></section>`}
function forecastPage(){
 const item=food(id),base=price(),estimate=forecast(D,city,id),mae=D.errors[item],u=unit(id);
 const cases=D.cases.filter(x=>x.city===city&&x.product===item);
 return `<div class="intro"><h1>One-week forecast</h1><p>Pick a city and food to estimate the next price from the ${fmt(dates[last])} release.</p><div class="controls">${cities()}${products()}${btn(ico('plus')+' Add to basket',`data-add="${id}"`)}</div></div>
 <div class="grid"><section class="card soft"><div class="tag">Estimate for ${fmt(future)}</div><h2>${city} · ${item} <span lang="ur">${ur(id)}</span></h2><div class="big">${rs(estimate)} <small>/ ${u}</small></div>
 <div class="inline">${change(pct(estimate,base))} <span>from ${rs(base)} on ${fmt(dates[last],false)}</span></div>
 <div class="call warn">Across five cities, this model’s average error for ${item.toLowerCase()} was <b>${rs(mae)} per ${u}</b> in the test. Actual prices can move further.</div>
 <details open><summary>How the estimate works</summary><p>${D.chosen==='Linear momentum'?`The fitted regression adds ${D.model.coef[0].toFixed(5)} times the last price change (${rs(base-price(city,id,last-1))}) to the current price. A small negative coefficient pulls the estimate slightly back towards the previous week.`:D.chosen+' uses recent prices and changes.'} The app uses a refit on all eligible dates after testing.</p></details></section>
 <section class="card"><h2>Model comparison</h2><p class="dim sub">480 held-out prices · Error in PKR per listed unit</p>${table(['Method','MAE','RMSE'],D.scores.slice().sort((a,b)=>a.mae-b.mae).map(m=>`<tr><td>${m.method===D.chosen?'<b>'+m.method+'</b>':m.method}</td><td>${num(m.mae)}</td><td>${num(m.rmse)}</td></tr>`).join(''))}<p class="dim space">Lower is better. The last observed price was the strongest benchmark. The highlighted model had the lowest validation MAE among the trained models.</p></section></div>
 <section class="card"><div class="row"><h2>${city} · ${item} forecast history</h2>${btn(ico('down')+' Export test results','data-export="test"')}</div><p class="dim sub">Fixed test model · Actual and predicted PKR per ${u} · Eight weeks</p>${table(['Target date','Actual','Estimated','Absolute error'],cases.map(x=>`<tr><td>${fmt(x.target_date)}</td><td>${rs(x.actual)}</td><td>${rs(x.predicted)}</td><td>${rs(Math.abs(x.predicted-x.actual))}</td></tr>`).join(''))}</section>`;
}
const cartIds=()=>ids.filter(p=>Number(cart[p])>0);
const total=(c,estimate=false)=>cartIds().reduce((s,p)=>s+cart[p]*(estimate?forecast(D,c,p):price(c,p)),0);
function basket(){
 const selected=cartIds();
 return `<div class="intro"><h1>My grocery basket</h1><p>Compare the same quantities in every city. Prices exclude travel and delivery.</p><div class="controls">${cities()}${week()}${btn('Load sample basket','id="sample"')}</div></div><div class="grid basketcols">
 <section class="card"><div class="row"><h2>${city} · ${fmt(dates[index])}</h2>${selected.length?btn(ico('down')+' Export CSV','data-export="basket"'):''}</div>
 ${selected.length?table(['Food','PKR / unit','Quantity','Subtotal',''],selected.map(p=>`<tr><td><b>${food(p)}</b><small>${unit(p)}</small></td><td>${num(price(city,p))}</td><td><div class="quantity">${btn('−',`data-minus="${p}" aria-label="Decrease ${food(p)}"`)}<input aria-label="Quantity for ${food(p)}" type="number" min="0.01" max="999" step="0.01" value="${cart[p]}" data-qty="${p}">${btn('+',`data-add="${p}" aria-label="Increase ${food(p)}"`)}</div></td><td>${rs(cart[p]*price(city,p))}</td><td>${btn('×',`data-remove="${p}" aria-label="Remove ${food(p)}"`,'remove')}</td></tr>`).join('')):'<p class="empty">Your basket is empty. Choose an item below or load the sample.</p>'}
 <div class="controls space">${products()}${btn(ico('plus')+' Add item','id="add"','primary')}</div>
 ${selected.length?`<p class="dim space">Total at published city averages</p><h2 class="big">${rs(total(city))}</h2>${index===last?`<p>${fmt(future)} model estimate <b>${rs(total(city,true))}</b></p>`:''}<p class="dim space">Quantities use kg, litres or dozens. Totals use full precision before rounding. A small purchase may cost more per unit than a bulk pack.</p>`:''}</section>
 ${selected.length?ranking(c=>total(c),'Basket by city','Same quantities · '+fmt(dates[index]),'Compare with travel costs before switching markets.'):'<section class="card soft"><h2>Try a weekly shop</h2><p class="space">The sample contains 5 kg flour, 2 kg rice, 1 L oil, a dozen eggs and 1 kg tomatoes. Edit every quantity to suit your household.</p></section>'}</div>`
}
function survey(){
 const now=new Date(Date.now()+5*3600000).toISOString().slice(0,10);
 const ordered=notes.map((z,i)=>({...z,i})).sort((a,b)=>b.date.localeCompare(a.date)||a.p-b.p||a.price-b.price);
 return `<div class="intro"><h1>Market survey</h1><p>Collect anonymous shop quotes separately from the official city averages. Entries stay in this browser. Export a CSV before moving to another device.</p></div>
 <div class="grid"><form class="card" id="survey"><h2>Record a local price</h2><div class="pair"><label>Survey date<input id="when" type="date" value="${now}" max="${now}" required></label><div class="field">City${cities()}</div><label>Market name<input id="market" maxlength="55" placeholder="e.g. Raja Bazaar" required></label><label>Anonymous shop code<input id="code" maxlength="10" pattern="[A-Za-z0-9]{1,10}" placeholder="e.g. S01" required></label><div class="field">Food item${products()}</div><label id="sprice"><span>PKR per ${unit(id)}</span><input id="amount" type="number" step=".01" min=".01" max="100000" required placeholder="0.00"></label></div><p class="dim space" id="grade">${D.items[id][4]}</p><p class="status" role="alert"></p>${btn('Save quote','type="submit"','primary')}</form>
 <section class="card soft"><h2>Survey checklist</h2><p class="space">Record the same grade and unit in each market. Convert a bulk quote to its unit price first.</p><p class="space">Use S01 or S02 instead of names or contact details. Use the same code when revisiting a stall.</p><p class="space">Compare rows for the same day and food. Repeat each week. The model only uses PBS data.</p></section></div><section class="card"><div class="row"><h2>Local quotes (${notes.length})</h2>${btn(ico('down')+' Export survey CSV','data-export="notes"')}</div>
 ${ordered.length?table(['Date','City','Market','Code','Item','Unit','PKR',''],ordered.map(z=>`<tr><td>${fmt(z.date)}</td><td>${esc(z.city)}</td><td>${esc(z.market)}</td><td>${esc(z.code)}</td><td>${food(z.p)}</td><td>${unit(z.p)}</td><td>${num(z.price)}</td><td>${btn('Delete',`data-delete="${z.i}"`,'remove')}</td></tr>`).join('')):'<p class="empty">No shop quotes yet. You can export an empty template.</p>'}</section>`
}
function render(){
 $('#tabs').innerHTML=[['home','home','Overview'],['forecast','line','Forecast'],['survey','book','Market survey']].map(([k,i,t])=>go(k,ico(i)+t,k===page?'on':'')).join('');
 badge();$('#main').innerHTML=({home,forecast:forecastPage,basket,survey})[page]();draw();
}
function move(k){page=k;query='';if(k==='forecast')index=last;render();window.scrollTo(0,0)}
function qty(p,v){
 if(!Number.isFinite(v)||v<0||v>999){say('Enter a quantity between 0.01 and 999.');return false}
 if(v===0)delete cart[p];else cart[p]=Number(v.toFixed(2));
 const kept=save('basket',cart);badge();if(page==='basket')render();
 if(!kept)say('Storage unavailable. This basket will last until reload.');else if(page!=='basket')say(food(p)+' added to your basket.');
 return true;
}
function download(k){
 let rows;
 if(k==='notes')rows=[['date','city','market','shop_code','product','unit','grade','price_pkr','source'],...notes.map(z=>[z.date,z.city,z.market,z.code,food(z.p),unit(z.p),D.items[z.p][4],z.price,'Field survey'])];
 if(k==='prices')rows=[['date','city','product','unit','grade','min_pkr','price_pkr','max_pkr','source_url'],...ids.map(p=>[dates[index],city,food(p),unit(p),D.items[p][4],rec(city,p)[1],price(city,p),rec(city,p)[2],D.sources[index]])];
 if(k==='basket')rows=[['date','city','product','unit','quantity','unit_price_pkr','total_pkr'],...cartIds().map(p=>[dates[index],city,food(p),unit(p),cart[p],price(city,p),(cart[p]*price(city,p)).toFixed(2)])];
 if(k==='test')rows=[['city','product','target_date','actual','predicted'],...D.cases.map(x=>[x.city,x.product,x.target_date,x.actual,x.predicted])];
 const safe=v=>'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
 const url=URL.createObjectURL(new Blob(['\uFEFF'+rows.map(r=>r.map(safe).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='BazaarPK_'+k+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;const a=b.dataset;
 if(a.page)move(a.page);
 if(a.city){city=a.city;render()}
 if(a.span){span=+a.span;render()}
 if(a.item){id=+a.item;render();$('.grid').scrollIntoView({block:'center'})}
 if(a.add||b.id==='add'){const p=+(a.add||id);qty(p,(cart[p]||0)+1)}
 if(a.minus)qty(a.minus,Math.max(0,cart[a.minus]-1));
 if(a.remove)qty(a.remove,0);
 if(b.id==='sample'&&(!cartIds().length||confirm('Replace your current basket with the sample?'))){cart={1:5,2:2,13:1,11:1,23:1};save('basket',cart);render()}
 if(a.export)download(a.export);
 if(a.delete!=null&&confirm('Delete this survey entry?')){notes.splice(+a.delete,1);if(!save('notes',notes))say('Local storage unavailable');render()}
});
document.addEventListener('input',e=>{if(e.target.id==='find'){query=e.target.value;$('#list').innerHTML=prices()}});
document.addEventListener('change',e=>{
 const el=e.target,v=el.value;
 if(el.dataset.qty){if(!el.checkValidity()||+v<=0||!qty(el.dataset.qty,+v)){el.value=cart[el.dataset.qty];say('Use 0.01 to 999, with at most two decimal places.')}return}
 if(el.id==='city')city=v;else if(el.id==='date')index=+v;else if(el.id==='food')id=+v;else return;
 if(page==='survey'){$('#sprice span').textContent='PKR per '+unit(id);$('#grade').textContent=D.items[id][4];$('#amount').value='';return}
 render()
});
document.addEventListener('submit',e=>{
 e.preventDefault();if(e.target.id!=='survey')return;
 const z={date:$('#when').value,city,market:$('#market').value.trim(),code:$('#code').value.trim().toUpperCase(),p:id,price:+$('#amount').value};
 if(!z.market||/^[=+\-@]/.test(z.market)){$('.status').textContent='Enter a valid market name.';return}
 if(notes.some(n=>n.date===z.date&&n.city===city&&n.code===z.code&&n.market.toLowerCase()===z.market.toLowerCase()&&n.p===id)){$('.status').textContent='A quote already exists for this shop, date and item.';return}
 notes.push(z);const ok=save('notes',notes);render();say(ok?'Quote saved on this device.':'Storage unavailable. Export your CSV before reloading.')
});
window.addEventListener('resize',draw);render();document.fonts.ready.then(draw);
