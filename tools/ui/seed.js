/* For screenshots of member pages, self-contained (ND check evals this file alone). Signs in as the Lab Director
   (admin@example.com is one on a local server, through the admin_emails secret), approves the wombat story's extras, and
   leaves one story waiting for review. A second run finds everything done and copes.
   Resolves to window.SEED = { review, writer, klass, extras, desk, desk2, friday, shelf ... } (addresses). */
(async function () {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const until = async (f, what, ms = 40000) => { const end = Date.now() + ms; for (;;) { let v; try { v = f(); } catch (e) { v = null; } if (v) return v; if (Date.now() > end) throw new Error('waiting for ' + what); await wait(200); } };
  const call = async (name, ...a) => { const r = await anvil.server.call(name, ...a); if (r && r.__oops__) throw new Error(name + ': ' + r.__oops__); return r; };
  const soft = async (name, ...a) => { try { return await call(name, ...a); } catch (e) { return { error: String(e.message || e) }; } };
  return { error: 'replaced below' };
})();
