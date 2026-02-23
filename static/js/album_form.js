/* ══════════════════════════════════════════════════════════════════════
   album_form.js — скрипти форми додавання / редагування альбому
   ══════════════════════════════════════════════════════════════════════ */

/**
 * Показує попередній перегляд обкладинки при введенні URL
 */
function initCoverPreview() {
  const input   = document.getElementById('cover-url-input');
  const preview = document.getElementById('cover-preview');
  const ph      = document.getElementById('cover-placeholder');

  if (!input || !preview) return;

  function updatePreview() {
    const url = input.value.trim();
    if (url) {
      preview.src = url;
      preview.style.display = 'block';
      if (ph) ph.style.display = 'none';
      preview.onerror = () => {
        preview.style.display = 'none';
        if (ph) ph.style.display = 'flex';
      };
    } else {
      preview.style.display = 'none';
      if (ph) ph.style.display = 'flex';
    }
  }

  input.addEventListener('input', updatePreview);
  updatePreview(); // при завантаженні (режим редагування)
}

/**
 * Лічильник треків у textarea
 */
function initTrackCounter() {
  const textarea = document.getElementById('tracklist-input');
  const counter  = document.getElementById('track-count');

  if (!textarea || !counter) return;

  function updateCount() {
    const count = textarea.value
      .split('\n')
      .filter(line => line.trim().length > 0)
      .length;
    counter.textContent = count > 0 ? `${count} трек${count === 1 ? '' : 'и'}` : '';
  }

  textarea.addEventListener('input', updateCount);
  updateCount();
}

document.addEventListener('DOMContentLoaded', () => {
  initCoverPreview();
  initTrackCounter();
});
