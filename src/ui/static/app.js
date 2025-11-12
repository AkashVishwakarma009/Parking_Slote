// Small UI interactions: flash dismissal and table filtering
(function(){
  // Dismiss flash
  document.querySelectorAll('.flash .flash-close').forEach(btn=>{
    btn.addEventListener('click',()=>{
      const item = btn.closest('.flash');
      item?.parentElement?.removeChild(item);
    });
  });
  // Auto-hide flash after 5s
  setTimeout(()=>{
    document.querySelectorAll('.flash').forEach(el=>{
      el.style.transition = 'opacity .4s ease, transform .4s ease';
      el.style.opacity = '0';
      el.style.transform = 'translateY(6px)';
      setTimeout(()=>el.remove(), 450);
    });
  }, 5000);

  // Client-side filter for available slots
  const filter = document.getElementById('slot-filter');
  const table = document.getElementById('available-table');
  if(filter && table){
    filter.addEventListener('input', ()=>{
      const q = filter.value.toLowerCase();
      table.querySelectorAll('tbody tr').forEach(tr =>{
        const text = tr.innerText.toLowerCase();
        tr.style.display = text.includes(q) ? '' : 'none';
      });
    });
  }
})();
