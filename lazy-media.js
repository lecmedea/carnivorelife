'use strict';
(() => {
 const images=[...document.querySelectorAll('svg image[data-src]')];
 function load(el){el.setAttribute('href',el.dataset.src);el.removeAttribute('data-src');}
 if(!('IntersectionObserver' in window)){images.forEach(load);return;}
 const observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){load(e.target);observer.unobserve(e.target);}},{rootMargin:'450px'});
 images.forEach(el=>observer.observe(el));
})();
