
(function(){
  var root=document.documentElement;
  var saved=localStorage.getItem('pg-theme');
  if(saved){root.setAttribute('data-theme',saved);}
  document.querySelectorAll('.theme-toggle').forEach(function(b){
    b.addEventListener('click',function(){
      var now=root.getAttribute('data-theme');
      var next=now==='dark'?'light':(now==='light'?'dark':(window.matchMedia('(prefers-color-scheme: dark)').matches?'light':'dark'));
      root.setAttribute('data-theme',next);
      localStorage.setItem('pg-theme',next);
    });
  });
  var filter=document.getElementById('langFilter');
  if(filter){
    var cards=[].slice.call(document.querySelectorAll('#langGrid .lang-card'));
    var empty=document.getElementById('langEmpty');
    filter.addEventListener('input',function(){
      var q=filter.value.trim().toLowerCase(),shown=0;
      cards.forEach(function(c){
        var hit=c.textContent.toLowerCase().indexOf(q)>-1;
        c.style.display=hit?'':'none'; if(hit)shown++;
      });
      if(empty)empty.hidden=shown>0;
    });
  }
  var panel=document.getElementById('searchPanel'),input=document.getElementById('searchInput'),list=document.getElementById('searchResults');
  var index=null;
  function open(){ if(!panel)return; panel.hidden=false; input.focus(); load(); }
  function close(){ if(panel)panel.hidden=true; }
  function load(){
    if(index)return;
    fetch((location.pathname.indexOf('/languages/')>-1||location.pathname.indexOf('/modules/')>-1||location.pathname.indexOf('/docs/')>-1||location.pathname.indexOf('/skills/')>-1?'../':'')+'data/library.json')
      .then(function(r){return r.json()}).then(function(d){index=d.items||[]}).catch(function(){index=[]});
  }
  document.querySelectorAll('.search-open').forEach(function(b){b.addEventListener('click',open)});
  document.querySelectorAll('.search-close').forEach(function(b){b.addEventListener('click',close)});
  document.addEventListener('keydown',function(e){
    if(e.key==='/'&&document.activeElement.tagName!=='INPUT'){e.preventDefault();open();}
    if(e.key==='Escape')close();
  });
  if(input){
    input.addEventListener('input',function(){
      if(!index)return;
      var q=input.value.trim().toLowerCase();
      list.innerHTML='';
      if(!q)return;
      index.filter(function(it){return (it.t+' '+it.d).toLowerCase().indexOf(q)>-1}).slice(0,12).forEach(function(it){
        var li=document.createElement('li');
        var a=document.createElement('a');
        a.href=(it.href.indexOf('/')===0?'..'+it.href:it.href);
        a.innerHTML='<strong>'+it.t+'</strong><small>'+it.d+'</small>';
        li.appendChild(a);list.appendChild(li);
      });
    });
  }
})();
