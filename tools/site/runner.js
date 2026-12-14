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
document.addEventListener('click',function(ev){
var b=ev.target.closest?ev.target.closest('.run-btn'):null;if(!b)return;
var w=b.closest('.code-run');var src=w.querySelector('.code-src');
var out=w.querySelector('.run-out');
if(!out){out=document.createElement('pre');out.className='run-out run-pending';out.textContent='выполняю…';w.appendChild(out);}
b.disabled=true;out.className='run-out run-pending';out.textContent='выполняю…';
fetch('https://1uoeig61an-8765.hosted.obvious.ai/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:w.dataset.kind||'vira',code:src.textContent})})
.then(function(r){return r.json()})
.then(function(d){
if(d.ok){out.className='run-out run-ok';out.textContent=d.stdout||'(пустой вывод)';}
else{out.className='run-out run-err';out.textContent=(d.stderr||'ошибка')+(d.exit!=null?'\nкод завершения: '+d.exit:'');}
out.textContent+='\n— '+d.ms+' мс';b.disabled=false;})
.catch(function(err){out.className='run-out run-err';out.textContent='плейграунд недоступен: '+err;b.disabled=false;});
});
})();
</script>
