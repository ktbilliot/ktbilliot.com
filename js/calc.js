(function(){
  var RATE=220, PER_MILE=1;
  var ft=document.getElementById('lf'), mode=document.getElementById('mode'), mi=document.getElementById('miles');
  if(!ft) return;
  var money=function(n){return '$'+n.toLocaleString('en-US',{minimumFractionDigits:0,maximumFractionDigits:2});};
  function calc(){
    var lf=Math.max(0,parseFloat(ft.value)||0);
    var miles=Math.max(0,parseFloat(mi.value)||0);
    var del=mode.value==='delivery';
    document.getElementById('milesWrap').style.display=del?'block':'none';
    var base=lf*RATE, rt=miles*2, fee=del?rt*PER_MILE:0;
    document.getElementById('o-base').textContent=money(base);
    document.getElementById('o-lf').textContent=lf+' ft × $'+RATE;
    document.getElementById('o-rt').textContent=del?(rt+' round-trip miles × $'+PER_MILE):'Pickup at the shop (free)';
    document.getElementById('o-fee').textContent=money(fee);
    document.getElementById('o-total').textContent=money(base+fee);
  }
  [ft,mode,mi].forEach(function(e){e.addEventListener('input',calc);e.addEventListener('change',calc);});
  calc();
})();
