(function(){
  var box,list,index;
  function show(i){
    index=(i+list.length)%list.length;
    var a=list[index];
    box.querySelector('img').src=a.href;
    box.querySelector('img').alt=a.dataset.title;
    box.querySelector('b').textContent=a.dataset.title;
    box.querySelector('span').textContent=a.dataset.desc+' (AI 생성 예시 이미지)';
  }
  function build(){
    box=document.createElement('dialog');
    box.className='lightbox';
    box.innerHTML='<button type="button" class="lb-close" aria-label="닫기">×</button><img alt=""><p><b></b><span></span></p><div class="lb-nav"><button type="button" class="lb-prev">이전</button><button type="button" class="lb-next">다음</button></div>';
    document.body.appendChild(box);
    box.addEventListener('click',function(e){
      if(e.target===box||e.target.classList.contains('lb-close'))box.close();
      else if(e.target.classList.contains('lb-prev'))show(index-1);
      else if(e.target.classList.contains('lb-next'))show(index+1);
    });
    box.addEventListener('keydown',function(e){
      if(e.key==='ArrowLeft')show(index-1);
      if(e.key==='ArrowRight')show(index+1);
    });
  }
  document.addEventListener('click',function(e){
    var a=e.target.closest('a.shot');
    if(!a||!window.HTMLDialogElement||e.ctrlKey||e.metaKey||e.shiftKey)return;
    e.preventDefault();
    if(!box)build();
    list=Array.prototype.slice.call(a.closest('.gallery-grid').querySelectorAll('a.shot'));
    box.showModal();
    box.querySelector('.lb-nav').hidden=list.length<2;
    show(list.indexOf(a));
  });
})();
