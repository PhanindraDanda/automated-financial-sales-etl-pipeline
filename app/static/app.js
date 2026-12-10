const fmt=n=>new Intl.NumberFormat('en-GB',{style:'currency',currency:'GBP'}).format(n||0);
const safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let trend,cats;
async function load(){
 const [s,m,c,t,r]=await Promise.all(['/api/summary','/api/monthly','/api/categories','/api/transactions','/api/runs'].map(u=>fetch(u).then(x=>x.json())));
 revenue.textContent=fmt(s.revenue);profit.textContent=fmt(s.profit);orders.textContent=s.orders;units.textContent=s.units;
 if(trend)trend.destroy();trend=new Chart(document.getElementById('trend'),{type:'bar',data:{labels:m.map(x=>x.month),datasets:[{label:'Revenue',data:m.map(x=>x.revenue),backgroundColor:'#3478f6',borderRadius:5},{label:'Profit',data:m.map(x=>x.profit),backgroundColor:'#51c6d8',borderRadius:5}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'bottom'}},scales:{x:{grid:{display:false}},y:{grid:{color:'#edf0f5'}}}}});
 if(cats)cats.destroy();const colors=['#3478f6','#51c6d8','#8b7cf6','#f3b45c','#50b78e'];cats=new Chart(document.getElementById('cats'),{type:'doughnut',data:{labels:c.map(x=>x.category),datasets:[{data:c.map(x=>x.revenue),backgroundColor:colors,borderWidth:3,borderColor:'#fff'}]},options:{cutout:'70%',plugins:{legend:{display:false}}}});
 legend.innerHTML=c.map((x,i)=>`<span style="--c:${colors[i%colors.length]}">${safe(x.category)}</span>`).join('');
 rows.innerHTML=t.length?t.map(x=>`<tr><td>${safe(x.id)}</td><td>${x.date}</td><td>${safe(x.customer)}</td><td>${safe(x.product)}</td><td>${fmt(x.sales)}</td><td>${fmt(x.profit)}</td></tr>`).join(''):'<tr><td colspan="6">No transactions yet. Upload a dataset to begin.</td></tr>';
 runlist.innerHTML=r.length?r.map(x=>`<div class="run"><b>${safe(x.file)} · ${x.loaded} loaded / ${x.rejected} rejected</b><span>${x.status}</span></div>`).join(''):'No pipeline activity yet.';
}
document.getElementById('form').addEventListener('submit',async e=>{e.preventDefault();const f=e.target.querySelector('input').files[0];if(!f)return;message.textContent='Processing data…';const fd=new FormData();fd.append('file',f);try{const res=await fetch('/api/etl/run',{method:'POST',body:fd}),d=await res.json();if(!res.ok)throw Error(d.error);message.textContent=`Completed: ${d.rows_loaded} loaded, ${d.rows_rejected} rejected from ${d.rows_read} rows.`;await load()}catch(err){message.textContent='Pipeline error: '+err.message}});
load();
