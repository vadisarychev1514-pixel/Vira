<script>
(function(){
var nav=document.querySelector('.nav');
document.addEventListener('pointermove',function(e){
if(nav){var r=nav.getBoundingClientRect();nav.style.setProperty('--mx',(e.clientX-r.left)+'px');nav.style.setProperty('--my',(e.clientY-r.top)+'px');}
var t=e.target&&e.target.closest?e.target.closest('.cards a'):null;
if(t){var r2=t.getBoundingClientRect();t.style.setProperty('--mx',(e.clientX-r2.left)+'px');t.style.setProperty('--my',(e.clientY-r2.top)+'px');}
},{passive:true});
var pb=document.createElement('div');pb.className='read-progress';document.body.appendChild(pb);
addEventListener('scroll',function(){var h=document.documentElement;var p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);pb.style.transform='scaleX('+p+')';},{passive:true});
var meta=document.querySelector('meta[name="vira-play-api"]');
var API=(meta&&meta.content)?meta.content:'/api/run';
document.addEventListener('click',function(ev){
var b=ev.target.closest?ev.target.closest('.run-btn'):null;if(!b)return;
var w=b.closest('.code-run');var src=w.querySelector('.code-src');
var out=w.querySelector('.run-out');
if(!out){out=document.createElement('pre');out.className='run-out run-pending';out.textContent='выполняю…';w.appendChild(out);}
b.disabled=true;out.className='run-out run-pending';out.textContent='выполняю…';
function doFetch(url){return fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:src.textContent})}).then(function(r){if(!r.ok)throw new Error('status '+r.status);return r.json()});}
function showResult(d){
if(d.ok){out.className='run-out run-ok';out.textContent=d.stdout||'(пустой вывод)';}
else{out.className='run-out run-err';out.textContent=(d.stdout||d.stderr||'ошибка')+(d.exit!=null?'\nкод завершения: '+d.exit:'');}
out.textContent+='\n— '+d.ms+' мс';b.disabled=false;}
var CANDIDATES=[API,'/api/run','http://localhost:8765/api/run'].filter(function(u,i,a){return a.indexOf(u)===i;});
function tryNext(i){
  if(i>=CANDIDATES.length)throw new Error('all endpoints failed');
  return doFetch(CANDIDATES[i]).then(showResult).catch(function(e){return tryNext(i+1);});
}
tryNext(0).catch(function(err){out.className='run-out run-err';out.textContent='плейграунд недоступен — сервер не запущен (tools/playground_server.lang)';b.disabled=false;});
});
})();
</script>
