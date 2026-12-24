// Cookie consent and legacy contact form helpers for VENTBUREAU.
(function(){
  'use strict';
  // Mark enhancement only when this script actually runs; default markup/CSS remains usable without JS.
  document.documentElement.classList.add('js');
  var banner=document.getElementById('cookie');
  var accept=document.getElementById('cookie-ok');
  var necessary=document.getElementById('cookie-min');
  function setCookie(name,value){document.cookie=name+'='+value+'; max-age=31536000; path=/; SameSite=Lax';}
  function getCookie(name){return document.cookie.split(';').some(function(part){return part.trim()===name+'=1';});}
  function loadMetrika(){
    if(window.vbMetrikaLoaded)return;
    window.vbMetrikaLoaded=true;
    (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments);};m[i].l=1*new Date();k=e.createElement(t);a=e.getElementsByTagName(t)[0];k.async=1;k.src=r;a.parentNode.insertBefore(k,a);})(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym');
    window.ym(113732078,'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true});
  }
  function hide(){if(banner){banner.hidden=true;}}
  if(banner&&!getCookie('vb_cookie_ok'))banner.hidden=false;
  if(accept)accept.addEventListener('click',function(){setCookie('vb_cookie_ok','1');setCookie('vb_metrika','1');hide();loadMetrika();});
  if(necessary)necessary.addEventListener('click',function(){setCookie('vb_cookie_ok','1');setCookie('vb_metrika','0');hide();});
  if(getCookie('vb_cookie_ok')&&getCookie('vb_metrika'))loadMetrika();
  function goal(name){if(typeof window.ym==='function')window.ym(113732078,'reachGoal',name);}
  document.addEventListener('submit',function(e){if(e.target&&e.target.tagName==='FORM'&&e.target.id==='zayavka-form')goal('form_submit');},true);
  document.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('a[href^="tel:"]'):null;if(a)goal('phone_click');},true);
  var form=document.getElementById('zayavka-form');
  if(form){var tip=form.getAttribute('data-tip');if(tip){form.querySelectorAll('input[name="objekt"]').forEach(function(r){r.checked=(r.value===tip);});}}
/* Shared sitewide header menu */
  var header=document.querySelector('.top');
  var menuButton=header&&header.querySelector('.hamb');
  var menu=header&&header.querySelector('.nav');
  if(menuButton&&menu){
    function setMenuOpen(open,restoreFocus){
      menu.classList.toggle('open',open);
      menuButton.setAttribute('aria-expanded',String(open));
      if(!open&&restoreFocus)menuButton.focus();
    }
    menuButton.addEventListener('click',function(){
      setMenuOpen(menuButton.getAttribute('aria-expanded')!=='true',false);
    });
    menu.querySelectorAll('a').forEach(function(link){
      link.addEventListener('click',function(){setMenuOpen(false,false);});
    });
    document.addEventListener('keydown',function(e){
      if(e.key==='Escape'&&menuButton.getAttribute('aria-expanded')==='true'){
        setMenuOpen(false,true);
      }
    });
    document.addEventListener('click',function(e){
      if(menuButton.getAttribute('aria-expanded')==='true'&&!header.contains(e.target)){
        setMenuOpen(false,false);
      }
    });
    window.addEventListener('resize',function(){
      if(window.innerWidth>980)setMenuOpen(false,false);
    });
  }
  })();
