/* Small behaviours shared by the app and the server's own pages (/a/, /class/, /friday). The HTML comes from
   server_code/Pieces.py and Render.py, escaped there; here text only ever goes in with textContent.
     .asn-word[data-asn-why]   tap or Enter opens the explanation right after the word; Escape or a second tap closes it
     [data-asn-open="sure"]    opens and scrolls to #asn-sure          [data-asn-set="easy"]  switches the reading level
     [data-asn-print]          prints the page
     ASN.lastVisit()           when this browser was here before (seconds), for the "new" marks
     ASN.rec                   records a voice: start(), stop() -> Blob, cancel() */
(function () {
  var A = window.ASN = window.ASN || {};

  function close(b) {
    if (!b) return;
    b.setAttribute('aria-expanded', 'false'); b.removeAttribute('aria-describedby');
    var n = b.nextElementSibling; if (n && n.classList.contains('asn-why')) n.remove();
  }
  function openWord() { return document.querySelector('.asn-word[aria-expanded="true"]'); }
  var count = 0;
  function tap(b) {
    var was = openWord(); if (was) close(was);
    if (was === b) return;
    var n = document.createElement('span'); n.className = 'asn-why'; n.id = 'asn-why-' + (++count); n.setAttribute('role', 'status');
    b.after(n); b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-describedby', n.id);
    setTimeout(function () { n.textContent = b.getAttribute('data-asn-why') || ''; }, 20);   // filled after it exists, so it's read out
  }
  function show(key) {
    var d = document.getElementById('asn-' + key); if (!d) return false;
    d.open = true;
    d.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    var s = d.querySelector('summary'); if (s) s.focus({ preventScroll: true });
    return true;
  }
  A.show = show;

  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.asn-word,[data-asn-open],[data-asn-set],[data-asn-print]');
    if (!t) { if (!(e.target.closest && e.target.closest('.asn-why'))) close(openWord()); return; }
    if (t.classList.contains('asn-word')) return tap(t);
    if (t.hasAttribute('data-asn-print')) return window.print();
    if (t.hasAttribute('data-asn-open')) { if (show(t.getAttribute('data-asn-open'))) e.preventDefault(); return; }
    var box = t.closest('.asn-class'), want = t.getAttribute('data-asn-set'); if (!box) return;
    close(openWord()); box.setAttribute('data-asn-level', want);
    box.querySelectorAll('[data-asn-set]').forEach(function (b) { b.setAttribute('aria-pressed', String(b === t)); });
    box.querySelectorAll('[data-asn-is]').forEach(function (p) { p.hidden = p.getAttribute('data-asn-is') !== want; });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { var b = openWord(); if (b) { close(b); b.focus(); } } });
  if (/^#asn-[a-z]+$/.test(location.hash)) window.addEventListener('load', function () { show(location.hash.slice(5)); });

  /* The starters' recordings are theme files, and that server can't send a part of a file: jumping ahead fails, and an
     iPhone may not play them at all. So opening "Listen to it" fetches the small file whole. */
  document.addEventListener('toggle', function (e) {
    var a = e.target.id === 'asn-listen' && e.target.open && e.target.querySelector('audio');
    if (!a || a.dataset.whole || (a.getAttribute('src') || '').indexOf('/_/theme/') < 0) return;
    a.dataset.whole = '1';
    fetch(a.src).then(function (r) { if (!r.ok) throw r; return r.blob(); }).then(function (b) {
      var at = a.currentTime, on = !a.paused;
      a.src = URL.createObjectURL(b);
      if (at) a.currentTime = at;
      if (on) a.play().catch(function () {});
    }).catch(function () { delete a.dataset.whole; });   // the plain address still plays
  }, true);

  /* new since your last visit: a visit ends after 30 quiet minutes. Kept in this browser only. */
  A.lastVisit = function () {
    var key = 'adorablescience.visit', now = Date.now() / 1000, v = {};
    try { v = JSON.parse(localStorage.getItem(key)) || {}; } catch (e) { v = {}; }
    if (!v.now) v = { last: 0, now: now };
    else if (now - v.now > 1800) v = { last: v.now, now: now };
    else v.now = now;
    try { localStorage.setItem(key, JSON.stringify(v)); } catch (e) { return 0; }
    return v.last || 0;
  };

  A.openAll = function (el) { el.querySelectorAll("details").forEach(function (d) { d.open = true; }); };
  A.steps = function (el, n) { [].forEach.call(el.children, function (li, i) { li.classList.toggle("on", i <= n); }); };
  A.blobUrl = function (b) { return URL.createObjectURL(b); };

  /* recording: only after a press, and the microphone is let go the moment it stops */
  var R = null;
  function letGo() { if (R) { clearTimeout(R.timer); R.stream.getTracks().forEach(function (t) { t.stop(); }); } }
  A.rec = {
    can: function () { return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder); },
    start: function (max) {
      A.rec.cancel();
      return navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }).then(function (stream) {
        var type = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/ogg;codecs=opus'].find(function (m) { return MediaRecorder.isTypeSupported(m); });
        var m = new MediaRecorder(stream, type ? { mimeType: type, audioBitsPerSecond: 48000 } : {}), parts = [], me = { m: m, stream: stream, at: Date.now() };
        m.ondataavailable = function (e) { if (e.data.size) parts.push(e.data); };
        me.done = new Promise(function (ok) { m.onstop = function () { letGo(); me.secs = (Date.now() - me.at) / 1000; ok(new Blob(parts, { type: (m.mimeType || type || 'audio/webm').split(';')[0] })); }; });
        me.timer = setTimeout(function () { if (m.state === 'recording') m.stop(); }, (max || 180) * 1000);
        R = me; m.start(1000); return 'ok';
      }).catch(function (e) { return e && e.name === 'NotAllowedError' ? 'blocked' : 'none'; });
    },
    stop: function () { if (!R) return null; if (R.m.state === 'recording') R.m.stop(); return R.done; },
    seconds: function () { return R ? Math.round(R.secs || (Date.now() - R.at) / 1000) : 0; },
    cancel: function () { if (R) { if (R.m.state === 'recording') { R.m.onstop = null; R.m.stop(); } letGo(); R = null; } }
  };
})();
