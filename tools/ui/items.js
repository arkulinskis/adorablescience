/* Item sales (local App Server, no Stripe key = gate off): signs in as the Lab Director (admin), opens the Review
   desk -> "Item sales", checks it says the gate is off, closes it. Kit file (tools/payments_rollout.py), changed for
   Adorable Science: sign-in is #join (T.signIn/T.signUp from tools/ui/lib.js, which ui_test.py puts in front) and the
   admin works on #review (there is no #admin page). Resolves to {ok, log}. */
(async function () {
  const { $, $$, until, page, vis } = T;
  const log = [];
  const ok = (c, m) => { if (!c) throw new Error('FAILED: ' + m); log.push('ok   ' + m); };
  try {
    // the admin_emails App Secret the local server gets (ui_test.py) is admin@example.com
    if (!(await T.signIn('admin@example.com', T.PW))) await T.signUp('admin@example.com', T.PW);
    await until(() => $$('.as-nav a').some((a) => /Review desk/.test(a.textContent)), 'the admin has the Review desk tab');
    ok(true, 'signed in as the admin (Lab Director)');
    await page('#review', () => $$('button').some((b) => /Item sales/.test(b.textContent) && vis(b)));
    const btn = $$('button').find((b) => /Item sales/.test(b.textContent) && vis(b));
    ok(!!btn, 'the Review desk has the Item sales button');
    ok(!$$('.as-footer button').some((b) => /Support this app/.test(b.textContent) && vis(b)), 'gate off: no Support link in the footer');
    btn.click();
    await until(() => $('.item-sales') && /Gate off/.test($('.item-sales').textContent), 'Item sales dialog', 30000);
    ok(/No purchases yet|to review/.test($('.item-sales').textContent), 'Item sales: gate off, list drawn');
    $$('.item-sales button').find((b) => /Close/.test(b.textContent)).click();
    await until(() => !$('.item-sales'), 'dialog closes');
    ok(true, 'Item sales closes');
    log.push('PASSED');
    return { ok: true, log };
  } catch (e) {
    log.push(String(e && e.message || e));
    return { ok: false, log };
  }
})();
