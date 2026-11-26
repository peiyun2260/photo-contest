// 結果頁的看大圖：點照片開啟、左右切換、手機左右滑換張、往下滑關閉、上一頁關閉
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const lightbox = $('lightbox');
  const img = $('lb-img');
  const url = (id, thumb) => `photos/${id}${thumb ? '_t' : ''}.jpg`;
  let items = [];
  let index = 0;

  function show() {
    const item = items[index];
    if (!item) return;
    // 先放縮圖，大圖載完再換上
    img.src = url(item.id, true);
    img.alt = `${item.name} 拍的照片`;
    const full = new Image();
    full.onload = () => { if (items[index] === item && lightbox.open) img.src = full.src; };
    full.src = url(item.id, false);
    const cap = $('lb-caption');
    cap.textContent = '';
    const b = document.createElement('b');
    b.textContent = item.name;
    cap.append(b, `${items.length > 1 ? `${index + 1} / ${items.length}・` : ''}${item.votes} 票`);
    for (const n of lightbox.querySelectorAll('.lightbox__nav')) n.hidden = items.length < 2;
  }

  function step(delta) {
    if (items.length < 2) return;
    index = (index + delta + items.length) % items.length;
    show();
  }

  document.addEventListener('click', (e) => {
    const open = e.target.closest('[data-open]');
    if (open) {
      const group = open.closest('[data-gallery]');
      const buttons = group ? [...group.querySelectorAll('[data-open]')] : [open];
      items = buttons.map((b) => ({ id: b.dataset.id, name: b.dataset.name, votes: b.dataset.votes }));
      index = Math.max(0, buttons.indexOf(open));
      show();
      if (!lightbox.open) {
        lightbox.showModal();
        history.pushState({ lb: true }, '');
      }
      return;
    }
    const act = e.target.closest('[data-lb]');
    if (act) {
      if (act.dataset.lb === 'close') lightbox.close();
      if (act.dataset.lb === 'prev') step(-1);
      if (act.dataset.lb === 'next') step(1);
    }
  });

  lightbox.addEventListener('close', () => {
    img.removeAttribute('src');
    if (history.state && history.state.lb) history.back();
  });
  window.addEventListener('popstate', () => { if (lightbox.open) lightbox.close(); });
  lightbox.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });
  $('lb-stage').addEventListener('click', (e) => {
    if (e.target === e.currentTarget) lightbox.close();
  });

  let touch = null;
  lightbox.addEventListener('touchstart', (e) => {
    touch = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  lightbox.addEventListener('touchend', (e) => {
    if (!touch || e.touches.length) return;
    const zoomed = window.visualViewport && window.visualViewport.scale > 1.05;
    const dx = e.changedTouches[0].clientX - touch.x;
    const dy = e.changedTouches[0].clientY - touch.y;
    touch = null;
    if (zoomed) return;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) step(dx < 0 ? 1 : -1);
    else if (dy > 90 && dy > Math.abs(dx) * 1.5) lightbox.close();
  }, { passive: true });
})();
