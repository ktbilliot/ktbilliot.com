(function(){
  'use strict';
  /* ---- settings ---- */
  var RATE=220, PER_MILE=1;
  var MAX_FILES=10, MAX_MB=20, IMG_MAX_PX=1600, IMG_QUALITY=0.82;
  var OK_EXT=/\.(jpe?g|png|webp|gif|heic|heif|pdf)$/i;
  var form=document.getElementById('quote-form'); if(!form) return;
  var endpoint=form.getAttribute('data-endpoint')||'';
  var notConnected=/REPLACE_WITH/.test(endpoint)||!endpoint;
  var $=function(id){return document.getElementById(id);};
  var money=function(n){return '$'+n.toLocaleString('en-US',{minimumFractionDigits:0,maximumFractionDigits:2});};
  $('max-files').textContent=MAX_FILES; $('max-mb').textContent=MAX_MB;
  if(notConnected) $('dev-banner').hidden=false;

  /* ---- live estimate ---- */
  function estimate(){
    var lf=Math.max(0,parseFloat($('q-lf').value)||0);
    var del=$('q-mode').value==='Delivery';
    var mi=Math.max(0,parseFloat($('q-miles').value)||0);
    $('miles-wrap').hidden=!del;
    var base=lf*RATE, rt=mi*2, fee=del?rt*PER_MILE:0;
    $('e-lf').textContent=lf+' ft \u00d7 $'+RATE;
    $('e-base').textContent=money(base);
    $('e-del').textContent=del?(rt+' round-trip mi \u00d7 $'+PER_MILE):'Pickup (free)';
    $('e-fee').textContent=money(fee);
    $('e-total').textContent=money(base+fee);
    var eq=[].slice.call(form.querySelectorAll('input[name=equipment]:checked')).map(function(c){return c.value;});
    var cover=$('q-cover')&&$('q-cover').checked;
    var extras=eq.slice(); if(cover) extras.push('hinged full cover');
    var proj=$('q-project')?$('q-project').value:'';
    var cabinet=proj==='Outdoor kitchen'||proj==='Indoor cabinets or bar'||proj==='';
    if(!cabinet){
      $('e-eq').textContent='The running estimate is for cabinet work at $220 per linear foot. For planters, flags, displays, and other custom pieces, we will quote from your notes and photos.';
    } else {
      $('e-eq').textContent=extras.length?('You picked '+extras.join(', ')+'. Those are priced in your written quote, not in this estimate.'):'Equipment, a Trex top upgrade, and a hinged full cover are quoted separately. Standard 1x6 cypress tops are included.';
    }
    var projNote=proj?(' Project type: '+proj+'.'):'';
    $('estimate_summary').value=(cabinet?('Rough starting estimate (NOT a quote): '+lf+' ft x $'+RATE+' = '+money(base)+' including standard 1x6 cypress countertops; delivery '+(del?(rt+' round-trip miles x $'+PER_MILE+' = '+money(fee)):'pickup, $0')+'; total '+money(base+fee)+' before equipment, Trex upgrade, hinged full cover, and other options. Plumbing and electrical hookups not included.'):( 'Custom project request (not a linear-foot cabinet estimate). Delivery '+(del?(rt+' round-trip miles x $'+PER_MILE+' = '+money(fee)):'pickup, $0')+'. We will quote from your notes and photos.'))+projNote+(extras.length?(' Selected: '+extras.join(', ')+'.'):'');
  }
  ['q-lf','q-mode','q-miles','q-project'].forEach(function(id){if($(id)){$(id).addEventListener('input',estimate);$(id).addEventListener('change',estimate);}});

  /* ---- equipment sub-options ---- */
  [].forEach.call(form.querySelectorAll('input[data-sub]'),function(cb){
    var sub=$(cb.getAttribute('data-sub'));
    function sync(){sub.hidden=!cb.checked;[].forEach.call(sub.querySelectorAll('input,select'),function(i){i.disabled=!cb.checked;});estimate();}
    cb.addEventListener('change',sync); sync();
  });
  [].forEach.call(form.querySelectorAll('input[name=equipment],#q-cover,#q-counter'),function(c){c.addEventListener('change',estimate);});
  $('q-state').addEventListener('change',function(){$('state-hint').hidden=this.value!=='Other'&&this.value!=='Texas'&&this.value!=='Mississippi';});

  /* ---- files ---- */
  var files=[]; // {file, name, size}
  var list=$('file-list'), input=$('q-files');
  function fmt(b){return b>=1048576?(b/1048576).toFixed(1)+' MB':Math.max(1,Math.round(b/1024))+' KB';}
  function render(msg){
    list.innerHTML='';
    files.forEach(function(f,i){
      var li=document.createElement('li');
      var t=document.createElement('span'); t.textContent=f.name+' ('+fmt(f.file.size)+')';
      var b=document.createElement('button'); b.type='button'; b.textContent='Remove'; b.setAttribute('aria-label','Remove '+f.name);
      b.onclick=function(){files.splice(i,1);render();};
      li.appendChild(t); li.appendChild(b); list.appendChild(li);
    });
    if(msg){var li=document.createElement('li'); li.className='err'; li.style.background='#fbe7e0'; li.textContent=msg; list.appendChild(li);}
  }
  function isHeic(f){return /\.(heic|heif)$/i.test(f.name)||/heic|heif/i.test(f.type);}
  function shrink(file){ // returns Promise<File>; only for JPEG/PNG/WebP; others pass through
    return new Promise(function(res){
      if(!/^image\/(jpeg|png|webp)$/i.test(file.type)||!window.createImageBitmap||file.size<350000) return res(file);
      createImageBitmap(file).then(function(bmp){
        var s=Math.min(1,IMG_MAX_PX/Math.max(bmp.width,bmp.height));
        if(s>=1&&file.size<1500000) return res(file);
        var c=document.createElement('canvas'); c.width=Math.round(bmp.width*s); c.height=Math.round(bmp.height*s);
        c.getContext('2d').drawImage(bmp,0,0,c.width,c.height);
        c.toBlob(function(b){ if(!b||b.size>=file.size) return res(file);
          res(new File([b],file.name.replace(/\.\w+$/,'')+'.jpg',{type:'image/jpeg'})); },'image/jpeg',IMG_QUALITY);
      }).catch(function(){res(file);});
    });
  }
  input.addEventListener('change',function(){
    var msgs=[], incoming=[].slice.call(input.files);
    input.value='';
    var jobs=incoming.map(function(f){
      if(!(/^image\//.test(f.type)||f.type==='application/pdf'||OK_EXT.test(f.name))){msgs.push(f.name+': only images, HEIC, or PDF files are accepted.');return null;}
      return shrink(f).then(function(g){
        if(g.size>MAX_MB*1048576){msgs.push(f.name+' is over '+MAX_MB+' MB. Please send a smaller copy.');return;}
        if(files.length>=MAX_FILES){msgs.push('Only '+MAX_FILES+' files can be sent. Skipped '+f.name+'.');return;}
        files.push({file:g,name:g.name});
      });
    }).filter(Boolean);
    Promise.all(jobs).then(function(){render(msgs.join(' '));});
  });

  /* ---- validation ---- */
  function clear(){[].forEach.call(form.querySelectorAll('.invalid'),function(e){e.classList.remove('invalid');e.removeAttribute('aria-invalid');});
    [].forEach.call(form.querySelectorAll('.err.inline'),function(e){e.remove();}); $('form-errors').hidden=true;}
  function validate(){
    clear(); var errs=[];
    function bad(id,msg){var el=$(id);el.classList.add('invalid');el.setAttribute('aria-invalid','true');errs.push({id:id,msg:msg});
      var s=document.createElement('span');s.className='err inline';s.textContent=msg;el.parentNode.appendChild(s);}
    if(!$('q-name').value.trim()) bad('q-name','Please enter your name.');
    var ph=$('q-phone').value.replace(/\D/g,''); if(ph.length<10) bad('q-phone','Enter a phone number with area code.');
    if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test($('q-email').value.trim())) bad('q-email','Enter a valid email address.');
    if(!$('q-city').value.trim()) bad('q-city','Please enter your town.');
    if(!$('q-state').value) bad('q-state','Choose your state.');
    if(!$('q-project')||!$('q-project').value) bad('q-project','Choose what you want to build.');
    var proj=$('q-project')?$('q-project').value:'';
    var needsLength=proj==='Outdoor kitchen'||proj==='Indoor cabinets or bar';
    if(needsLength){var lf=parseFloat($('q-lf').value); if(!(lf>=1&&lf<=200)) bad('q-lf','Enter the total length in feet (1 to 200). A rough guess is fine.');}
    if($('q-mode').value==='Delivery'){var m=$('q-miles').value; if(m!==''&&!(parseFloat(m)>=0)) bad('q-miles','Enter miles as a number.');}
    if(!$('q-consent').checked){errs.push({id:'q-consent',msg:'Please check the box so we can contact you.'});}
    if(errs.length){
      var box=$('form-errors'); box.hidden=false; box.innerHTML='<strong>Please fix the following:</strong><ul>'+errs.map(function(e){return '<li>'+e.msg+'</li>';}).join('')+'</ul>';
      var f=$(errs[0].id); if(f&&f.scrollIntoView) f.scrollIntoView({behavior:'smooth',block:'center'}); if(f) f.focus({preventScroll:true});
    }
    return errs.length===0;
  }

  /* ---- submit ---- */
  form.addEventListener('submit',function(ev){
    ev.preventDefault(); estimate();
    if(!validate()) return;
    var st=$('q-status');
    if(notConnected){st.textContent='This form is not connected yet, so nothing was sent. Please reach us on Facebook Marketplace for now.';return;}
    var fd=new FormData(form); fd.delete('files'); fd.delete('attachments[]');
    files.forEach(function(f){fd.append('attachments[]',f.file,f.name);});
    var btn=$('q-submit'); btn.disabled=true; st.textContent='Sending'+(files.length?' your files':'')+'... please keep this page open.';
    fetch(endpoint,{method:'POST',body:fd,headers:{'Accept':'application/json'}}).then(function(r){
      if(!r.ok) throw new Error('bad status '+r.status);
      form.innerHTML='<div class="qsent"><strong>Thank you! Your request was sent.</strong><br>We will review your details and photos and follow up with a drawing and a written quote.</div>';
      window.scrollTo({top:form.getBoundingClientRect().top+window.scrollY-80,behavior:'smooth'});
    }).catch(function(){
      btn.disabled=false; st.textContent='Sorry, that did not go through. Please try again, or message us on Facebook Marketplace.';
    });
  });
  estimate();
})();
