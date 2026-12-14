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
})();
</script>
