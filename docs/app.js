(function(){var p=document.getElementById('szukaj'),k=[].slice.call(document.querySelectorAll('.karta')),
l=document.getElementById('licznik');function f(){var q=(p.value||'').toLowerCase().trim().split(/\s+/),n=0;
k.forEach(function(c){var t=c.getAttribute('data-szukaj'),ok=q.every(function(s){return t.indexOf(s)>-1});
c.classList.toggle('ukryta',!ok);if(ok)n++});l.textContent=n+' z '+k.length+' narzędzi'}p.addEventListener('input',f);f()})();
