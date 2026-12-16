/* "Talk to someone" popup for Reels.
 * Any element with a data-contact attribute opens a small form (phone number + message).
 * The form is sent to the endpoint in site.json "contact.endpoint" (see docs/contact-form.md).
 * tools/build_site.py copies this file to /assets/contact.js and adds the config tag to every
 * reel page that has a [data-contact] element, so a reel only needs the attribute on its button.
 */
(() => {
  const cfg = window.REEL_CONTACT || {};
  const church = cfg.church || 'our church';
  const triggers = document.querySelectorAll('[data-contact]');
  if (!triggers.length) return;

  const css = `
  .rc-back { position: fixed; inset: 0; z-index: 50; display: flex; align-items: flex-end; justify-content: center;
    background: rgba(4,5,6,.72); -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px);
    opacity: 0; visibility: hidden; transition: opacity .25s ease, visibility 0s linear .25s; overflow-y: auto; }
  .rc-back.open { opacity: 1; visibility: visible; transition: opacity .25s ease; }
  @media (min-height: 640px) and (min-width: 520px) { .rc-back { align-items: center; } }
  .rc-box { position: relative; width: 100%; max-width: 440px; margin: 16px; padding: 24px 20px 20px;
    border-radius: 20px; background: #101113; border: 1px solid rgba(255,255,255,.1);
    box-shadow: 0 0 60px rgba(255,77,79,.16), 0 24px 60px rgba(0,0,0,.6);
    color: #f7f8f8; font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    transform: translateY(16px); transition: transform .3s cubic-bezier(.2,.7,.2,1);
    -webkit-user-select: text; user-select: text; text-align: left; }
  .rc-back.open .rc-box { transform: none; }
  .rc-box h3 { font-size: 22px; font-weight: 600; letter-spacing: -.02em; margin: 0 32px 6px 0; line-height: 1.2; }
  .rc-box p { font-size: 15px; line-height: 1.5; color: #a0a5ad; margin: 0 0 16px; }
  .rc-x { position: absolute; top: 12px; right: 12px; width: 34px; height: 34px; border-radius: 50%; border: 0;
    background: rgba(255,255,255,.06); color: #d0d3d9; font-size: 20px; line-height: 34px; cursor: pointer; }
  .rc-box label { display: block; font-size: 13px; font-weight: 500; color: #d0d3d9; margin: 0 0 6px; }
  .rc-box label span { color: #6b7079; font-weight: 400; }
  .rc-box input, .rc-box textarea { display: block; width: 100%; margin: 0 0 14px; padding: 13px 14px; border-radius: 12px;
    border: 1px solid rgba(255,255,255,.14); background: #08090a; color: #f7f8f8; font: inherit; font-size: 16px;
    outline: none; -webkit-user-select: text; user-select: text; }
  .rc-box textarea { min-height: 110px; resize: vertical; line-height: 1.45; }
  .rc-box input:focus, .rc-box textarea:focus { border-color: #ff5c5f; box-shadow: 0 0 0 3px rgba(255,92,95,.18); }
  .rc-box .rc-hp { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; }
  .rc-send { display: block; width: 100%; padding: 15px 18px; border-radius: 999px; border: 0; cursor: pointer;
    font: inherit; font-size: 16px; font-weight: 600; color: #fff; background: linear-gradient(135deg, #ff4d4f, #ff8a5c);
    box-shadow: 0 0 24px rgba(255,77,79,.35); }
  .rc-send[disabled] { opacity: .6; cursor: default; }
  .rc-err { min-height: 20px; font-size: 14px; color: #ff8a8c; margin: -4px 0 10px; }
  .rc-done { text-align: center; padding: 8px 0 4px; }
  .rc-done .rc-tick { width: 56px; height: 56px; margin: 4px auto 14px; border-radius: 50%; display: grid; place-items: center;
    background: rgba(255,77,79,.12); border: 1px solid rgba(255,92,95,.5); color: #ff8a5c; font-size: 26px; }
  .rc-done h3 { margin-right: 0; }
  `;
  const style = document.createElement('style');
  style.textContent = css;
  document.head.append(style);

  const back = document.createElement('div');
  back.className = 'rc-back';
  back.innerHTML = `
    <div class="rc-box" role="dialog" aria-modal="true" aria-labelledby="rc-title">
      <button class="rc-x" type="button" aria-label="Close">×</button>
      <form class="rc-form" novalidate>
        <h3 id="rc-title">Talk to someone</h3>
        <p>Leave your number and a message. Someone from ${escapeHtml(church)} will reach out to you.</p>
        <label for="rc-phone">Phone or WhatsApp number</label>
        <input id="rc-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+91 98765 43210" maxlength="25" required>
        <label for="rc-msg">Message</label>
        <textarea id="rc-msg" name="message" maxlength="1000" placeholder="I'd like to know more, or please pray for me about…" required></textarea>
        <input class="rc-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <div class="rc-err" role="alert"></div>
        <button class="rc-send" type="submit">Send</button>
      </form>
      <div class="rc-done" hidden>
        <div class="rc-tick">✓</div>
        <h3>Thank you</h3>
        <p>We received your message. Someone will contact you soon.</p>
        <button class="rc-send rc-close" type="button">Close</button>
      </div>
    </div>`;
  document.body.append(back);

  const $ = sel => back.querySelector(sel);
  const form = $('.rc-form'), done = $('.rc-done'), err = $('.rc-err'), send = $('.rc-send');
  let lastFocus = null;

  // Keep keys and taps inside the popup from reaching the reel player (arrows / space change scenes).
  ['keydown', 'keyup', 'pointerdown', 'pointerup'].forEach(t => back.addEventListener(t, e => e.stopPropagation()));

  function open(e) {
    if (e) e.preventDefault();
    lastFocus = document.activeElement;
    form.hidden = false; done.hidden = true; err.textContent = '';
    back.classList.add('open');
    setTimeout(() => $('#rc-phone').focus(), 50);
  }
  function close() {
    back.classList.remove('open');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  triggers.forEach(t => t.addEventListener('click', open));
  form.addEventListener('input', () => { err.textContent = ''; });
  $('.rc-x').addEventListener('click', close);
  $('.rc-close').addEventListener('click', close);
  back.addEventListener('click', e => { if (e.target === back) close(); });
  back.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const phone = form.phone.value.trim();
    const message = form.message.value.trim();
    const digits = phone.replace(/\D/g, '');
    if (digits.length < 7 || digits.length > 15 || /[^\d\s+()\-.]/.test(phone)) {
      err.textContent = 'Please enter a valid phone number.'; form.phone.focus(); return;
    }
    if (!message) { err.textContent = 'Please write a short message.'; form.message.focus(); return; }
    if (!cfg.endpoint) { err.textContent = 'Sorry, messages are not switched on yet. Please try again later.'; return; }
    if (form.website.value) { form.hidden = true; done.hidden = false; return; } // bot

    err.textContent = ''; send.disabled = true; send.textContent = 'Sending…';
    const body = new URLSearchParams({
      phone, message,
      reel: cfg.reel || location.pathname,
      page: location.href.split('#')[0],
      lang: navigator.language || '',
    });
    try {
      // Google Apps Script web apps don't send CORS headers, so the response can't be read.
      // A network error still rejects, which is what we report.
      await fetch(cfg.endpoint, { method: 'POST', mode: 'no-cors', body });
      form.reset();
      form.hidden = true; done.hidden = false;
      $('.rc-close').focus();
    } catch (_) {
      err.textContent = 'Could not send. Check your connection and try again.';
    } finally {
      send.disabled = false; send.textContent = 'Send';
    }
  });

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
})();
