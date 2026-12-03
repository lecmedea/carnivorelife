'use strict';
(() => {
 const search=document.querySelector('#recipe-search'),category=document.querySelector('#recipe-category');
 if(!search||!category)return;
 const cards=[...document.querySelectorAll('.recipe-card')],count=document.querySelector('#recipe-count'),empty=document.querySelector('#recipe-empty');
 const normalize=value=>value.toLocaleLowerCase('ru').replaceAll('ё','е');
 function filter(){
  const terms=normalize(search.value).trim().split(/\s+/).filter(Boolean);let found=0;
  for(const card of cards){const match=(!category.value||card.dataset.category===category.value)&&terms.every(term=>normalize(card.dataset.search).includes(term));card.hidden=!match;if(match)found++;}
  count.textContent=`Найдено рецептов: ${found}`;empty.hidden=found>0;
 }
 search.addEventListener('input',filter);category.addEventListener('change',filter);
})();
