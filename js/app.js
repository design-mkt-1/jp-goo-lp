/* Wheel, countdown and the win dialog. UK: no form, the claim link signs up on the casino. */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── countdown: decorative, restarts at 23:59:59 on every load ── */
  var left = 24 * 3600 - 1;
  var tH = document.querySelector('[data-t="h"]');
  var tM = document.querySelector('[data-t="m"]');
  var tS = document.querySelector('[data-t="s"]');
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function tick() {
    tH.textContent = pad(Math.floor(left / 3600));
    tM.textContent = pad(Math.floor(left / 60) % 60);
    tS.textContent = pad(left % 60);
    if (left > 0) left -= 1;
  }
  tick();
  setInterval(tick, 1000);

  /* ── dialogs ── */
  var win = $('win');
  var claim = $('claim');
  function open(d) {
    document.querySelectorAll('dialog[open]').forEach(function (o) { if (o !== d) o.close(); });
    if (!d.open) d.showModal();
  }
  document.querySelectorAll('[data-close]').forEach(function (b) {
    b.addEventListener('click', function () { b.closest('dialog').close(); });
  });
  /* A click on the dimmed backdrop closes, like the X. */
  win.addEventListener('click', function (e) { if (e.target === win) win.close(); });

  /* ── wheel: one spin, always segment 1 (200% + 100 FS), which sits at 0deg ── */
  var wheel = $('wheel');
  var disc = wheel.querySelector('.wheel__disc');
  var spin = $('spin');
  var spun = false;

  function landed() {
    spin.disabled = false;
    spin.removeAttribute('aria-busy');
    spin.textContent = 'CLAIM BONUS';
    open(win);
  }

  spin.addEventListener('click', function () {
    if (spun) { location.href = claim.href; return; }
    spun = true;
    spin.disabled = true;
    spin.setAttribute('aria-busy', 'true');
    spin.textContent = 'SPINNING\u2026';
    if (reduced) {
      setTimeout(landed, 300);
      return;
    }
    /* Five full turns plus a few degrees inside segment 1, so it does not
       stop dead centre every time. Segment 1 spans -30deg..30deg. */
    var jitter = Math.round((Math.random() * 2 - 1) * 18);
    wheel.classList.add('is-spinning');
    disc.style.setProperty('--turn', (5 * 360 + jitter) + 'deg');
    var done = false;
    function finish() { if (!done) { done = true; landed(); } }
    disc.addEventListener('transitionend', finish, { once: true });
    setTimeout(finish, 5600);   // in case transitionend never fires
  });

}());
