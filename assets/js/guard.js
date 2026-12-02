/* If the sign-in service (Firebase) cannot load, say so instead of leaving "Loading…" on screen forever.
   Runs before the module scripts; waits up to 10 s, or fires immediately when a module script fails to load. */
(function(){
  var shown=false;
  function show(){
    var app=document.getElementById('app');
    if(shown||!app||!app.querySelector('[data-loading]'))return;
    shown=true;app.textContent='';
    var box=document.createElement('div');box.className='gate';box.setAttribute('role','alert');
    var h=document.createElement('h1');h.textContent='We could not load this page';
    var p=document.createElement('p');p.textContent='The sign-in service did not respond. Check your internet connection, turn off any ad blocker for this site, and try again.';
    var b=document.createElement('button');b.type='button';b.className='btn';b.textContent='Try again';b.addEventListener('click',function(){location.reload()});
    box.appendChild(h);box.appendChild(p);box.appendChild(b);app.appendChild(box);
  }
  var t=setTimeout(show,10000);
  /* a failed module (for example the Firebase SDK blocked by a network) fires "error" on its <script>; it does not bubble, so listen in the capture phase */
  window.addEventListener('error',function(e){if(e.target&&e.target.tagName==='SCRIPT'){clearTimeout(t);document.readyState==='loading'?document.addEventListener('DOMContentLoaded',show):show()}},true);
})();
