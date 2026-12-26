/* For screenshots of member pages, self-contained (ND check evals this file alone). Signs in as a Lab Director
   (admin@example.com is one on a local server, through the admin_emails secret), approves the wombat story's extras,
   publishes one Friday and one shelf, and leaves a story waiting for review. A second run, or two at once, finds things
   done and copes. Resolves to window.SEED = { story, klass, extras, words, review, desk, desk1, ... } (full addresses). */
(async function () {
  const log = [], $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const vis = (e) => !!e && e.getBoundingClientRect().width > 0 && !e.closest('[hidden]');
  const until = async (f, what, ms) => {
    const end = Date.now() + (ms || 40000);
    while (Date.now() < end) { try { const v = f(); if (v) return v; } catch (e) { /* not there yet */ } await sleep(150); }
    throw new Error('waiting for ' + what);
  };
  const type = (i, v) => {
    i.focus(); i.value = v;
    i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true }));
  };
  const page = async (hash) => {
    if (location.hash !== hash) window.UI_READY = false;
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash, hash, 60000); await sleep(500);
  };
  const button = (re) => $$('button').filter(vis).find((b) => re.test(b.textContent));
  const signedIn = () => !!button(/Sign out/);
  const fields = () => $$('.as-auth-card input[type=email], .as-auth-card input[type=password]').filter(vis);
  const pick = (sel, re) => {
    sel.value = Array.from(sel.options).find((o) => re.test(o.textContent)).value;
    sel.dispatchEvent(new Event('change', { bubbles: true }));
  };
  const field = (re) => {
    const l = $$('label.as-field').filter(vis).find((x) => re.test(x.textContent.trim()));
    return l && l.querySelector('input,textarea,select');
  };
  const step = async (name, f) => { try { await f(); } catch (e) { log.push(name + ': ' + (e.message || e)); } };
  const EMAIL = 'admin@example.com', PW = 'Hb-local-director-Kq7-2026';

  async function signIn(create) {
    await page('#join'); await until(() => fields().length === 2, 'the sign-in form');
    if (create) { button(/Create an account/).click(); await until(() => vis($('.as-perks')), 'the sign-up form'); }
    type(fields()[0], EMAIL); type(fields()[1], PW);
    const tick = $$('.as-auth-card input[type=checkbox]').find(vis);
    if (create && tick && !tick.checked) tick.click();
    $$('.as-auth-card .anvil-role-btn-primary button').find(vis).click();
    for (let i = 0; i < 60; i++) {
      await sleep(250);
      if (signedIn() && window.UI_READY) return true;
      if ($$('.anvil-role-msg-error').some(vis)) return false;
    }
    return signedIn();
  }

  try {
    if (!signedIn() && !(await signIn(false)) && !(await signIn(true)) && !(await signIn(false))) throw new Error('could not sign in');
    await until(() => $$('.as-nav a').some((a) => /Review desk/.test(a.textContent)), 'the Review desk tab');
    await page('#desk/extras');
    for (const kind of ['words', 'class', 'listen', 'sure', 'try']) {
      await step(kind, async () => {
        await page('#desk/extras/1/' + kind);
        const ok = button(/^Approve/);
        if (!ok) return;
        if (kind === 'try') type(field(/^Which adult/), 'Rita (example)');
        ok.click(); await until(() => location.hash === '#desk/extras', kind + ' approved', 20000);
      });
    }
    await step('friday', async () => {
      await page('#desk/friday');
      if ($('.asn-item')) return;
      type(field(/^Which Friday/), '2026-12-25'); pick(field(/^Story/), /wombat/i);
      type(field(/^A friendly hello/), 'Happy Friday! Here is a small animal with a square secret.');
      type(field(/^Fact or fluff/), 'Do the corners form inside the wombat?');
      type(field(/^The answer/), 'Fact. They form in the last part of the intestine.');
      button(/Publish the page/).click(); await until(() => $('.asn-item'), 'the Friday', 20000);
    });
    await step('shelf', async () => {
      await page('#desk/shelf');
      if (/:/.test($$('.asn-links').filter(vis).map((x) => x.textContent).join(''))) return;
      type(field(/^Theme/), 'Small and mighty'); type(field(/^One line about it/), 'Animals that do big things.');
      $$('.asn-tags input[type=checkbox]').forEach((c) => c.click());
      await sleep(300); button(/Put it up/).click(); await sleep(2500);
    });
    let review = '#review';
    await step('story', async () => {
      const row = () => $$('.as-labrow').find((r) => /octopuses/.test(r.textContent));
      await page('#lab');
      if (!row()) {
        await page('#write');
        const t = $$('.as-editor-main textarea'), s = $$('.as-editor-side select');
        type($('.as-editor-main input'), 'Screenshot: octopuses taste with their arms');
        type(t[0], 'Octopus suckers carry receptors that taste what they touch.');
        type(t[1], 'Octopuses can taste with their arms. Each sucker has chemical receptors, so touching is tasting [1]. '.repeat(2));
        pick(s[0], /Critters/); pick(s[1], /peer-reviewed/);
        type($('.as-src input[type=url]'), 'https://doi.org/10.1016/j.cell.2020.09.008');
        button(/Submit for review/).click();
        await until(() => location.hash === '#lab' && window.UI_READY && row(), 'submitted', 60000);
      }
      review = '#review/' + row().querySelector('a[href^="#article/"]').getAttribute('href').split('/')[1];
    });
    window.SEED = {
      review: review, lab: '#lab', story: '#article/1', klass: '#class/1', extras: '#extras/1', words: '#extras/1/words', first: '#first',
      desk: '#desk/extras', desk1: '#desk/extras/2/class', questions: '#desk/questions', deskfriday: '#desk/friday',
      deskshelf: '#desk/shelf', friday: '#friday', shelf: '#shelf', tries: '#try', front: '#landing'
    };
    return log.length ? Object.assign({ notes: log }, window.SEED) : window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e), notes: log };
  }
})();
