/* Online Pujari effects. Everything here is optional polish: the site works without it.
   Rules: one-time entrance effects, at most two looping animations per screen (hero image, languages ribbon),
   and a visible "Pause animations" control (also on automatically for prefers-reduced-motion). */
(function(){
  var root=document.documentElement,mq=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)');
  var saved=null;try{saved=localStorage.getItem('motion')}catch(e){}
  if(saved==='off'||(mq&&mq.matches&&saved!=='on'))root.setAttribute('data-motion','off');
  var off=function(){return root.getAttribute('data-motion')==='off'};

  /* header gains depth once the page scrolls */
  var hd=document.querySelector('header.top');
  if(hd){var f=function(){hd.classList.toggle('scrolled',window.scrollY>8)};f();window.addEventListener('scroll',f,{passive:true})}

  /* staggered entrance for grids and lists */
  var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12,rootMargin:'0px 0px -5% 0px'}):null;
  document.querySelectorAll('.cats,.lg,.fchips,.steps,.promise,.agrid,.pgrid,.values,.fcards,.cityc,.glance,.strip ul').forEach(function(c){
    Array.prototype.forEach.call(c.children,function(k,i){k.style.setProperty('--i',i)});
    if(io){c.classList.add('stg');io.observe(c)}
  });

  /* numbers count up once when the facts strip scrolls into view */
  var cio='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){
    if(!e.isIntersecting)return;cio.unobserve(e.target);if(off())return;
    var el=e.target,m=el.textContent.match(/^(\d+)(\+?)(.*)$/);if(!m)return;
    var end=+m[1],t0=null,n=document.createElement('span');n.className='num';el.textContent='';el.appendChild(n);el.appendChild(document.createTextNode(m[2]+m[3]));
    (function tick(t){t0=t0||t;var p=Math.min(1,(t-t0)/900),v=Math.round(end*(1-Math.pow(1-p,3)));n.textContent=v;if(p<1)requestAnimationFrame(tick)})(performance.now());
  })},{threshold:.6}):null;
  if(cio)document.querySelectorAll('.strip b').forEach(function(b){if(/^\d/.test(b.textContent))cio.observe(b)});

  /* pause / play animations (WCAG 2.2.2) */
  var fab=document.querySelector('.fab');
  if(fab){
    var b=document.createElement('button');b.type='button';b.className='mt';
    var ico=function(){b.innerHTML=off()?'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg>':'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg>';
      b.setAttribute('aria-label',off()?'Play animations':'Pause animations');b.setAttribute('aria-pressed',off()?'true':'false');b.title=b.getAttribute('aria-label')};
    ico();
    b.addEventListener('click',function(){var o=!off();root.setAttribute('data-motion',o?'off':'on');try{localStorage.setItem('motion',o?'off':'on')}catch(e){}ico()});
    fab.insertBefore(b,fab.firstChild);
  }
})();
