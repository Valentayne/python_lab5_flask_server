/* ══════════════════════════════════════════════════════════════════════
   main.js — глобальні скрипти сайту Скрябін
   ══════════════════════════════════════════════════════════════════════ */

/**
 * Автоматично прибирає flash-повідомлення через 3.5 секунди
 */
function initFlashMessages() {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.4s ease';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 400);
    }, 3100);
  });
}

/**
 * Підтвердження перед видаленням через data-атрибут.
 * Використання: <form data-confirm="Ви впевнені?">
 */
function initConfirmForms() {
  document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', e => {
      const msg = form.dataset.confirm || 'Ви впевнені?';
      if (!confirm(msg)) e.preventDefault();
    });
  });
}

document.addEventListener('DOMContentLoaded', () => {
  initFlashMessages();
  initConfirmForms();
});
