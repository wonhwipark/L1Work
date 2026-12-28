// Synthetic UI test of the packaged Work page in jsdom. argv: html path, label
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const [htmlPath, label] = process.argv.slice(2);
const html = fs.readFileSync(htmlPath, 'utf8');

function makeData() {
  return Array.from({ length: 164 }, (_, i) => ({ id: 'TEST-' + (i + 1), title: 'Work ' + (i + 1), ops: { urgent: i % 2 === 0 } }));
}

async function open(url, { secure }) {
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => { if (!/Not implemented/.test(String(e.message))) errors.push(String(e.message)); });
  const fixture = { mode: 'ok', scope: 'A', rev: 1 };
  const data = makeData();
  const dom = new JSDOM(html, {
    url, runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      w.fixture = fixture;
      w.scrollTo = () => {};
      w.Element.prototype.scrollIntoView = () => {};
      w.Response = Response;
      // Model a browser: randomUUID is absent outside secure contexts.
      const c = require('crypto').webcrypto;
      const cryptoObj = { getRandomValues: a => c.getRandomValues(a) };
      if (secure) cryptoObj.randomUUID = () => c.randomUUID();
      Object.defineProperty(w, 'crypto', { value: cryptoObj, configurable: true });
      w.fetch = async (path, opts) => {
        const u = new URL(path), args = u.searchParams, { mode, scope, rev } = fixture;
        const send = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json' } });
        if (mode === 'denied') return send({ status: 'denied' }, 403);
        if (mode === 'unsupported') return send({ status: 'unsupported' }, 503);
        if (u.pathname.endsWith('/api/works')) {
          const offset = +args.get('offset'), q = args.get('q');
          let rows = data.filter(x => x.title.includes(q) && (args.get('focus') === 'all' || x.ops.urgent));
          if (rev === 2) rows = rows.slice().reverse();
          return send({ scope, status: 'ok', offset, revision: String(rev).repeat(64), total: rows.length,
            next_offset: offset + 50 < rows.length ? offset + 50 : null, items: rows.slice(offset, offset + 50), stats: { urgent: 82 } });
        }
        if (!u.pathname.endsWith('/api/detail')) throw Error('unexpected path');
        if (mode === 'unbound') return send({ status: 'unbound' });
        const identity = { work_id: args.get('work_id'), run_id: 'run1', revision: 'rev1' };
        return send({ scope, status: 'ok', identity, detail: { ...identity, status: 'ok', title: 'Selection', events: [], evidence: [], workflow_refs: [] } });
      };
    },
  });
  return { dom, w: dom.window, d: dom.window.document, fixture, errors };
}

async function waitFor(fn, what, ms = 3000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { try { if (fn()) return; } catch (e) {} await new Promise(r => setTimeout(r, 20)); }
  throw Error('timeout: ' + what);
}
const click = (d, text) => [...d.querySelectorAll('button')].find(b => b.textContent === text).click();

(async () => {
  const results = [];
  const step = async (name, fn) => { try { await fn(); results.push('PASS ' + name); } catch (e) { results.push('FAIL ' + name + ' :: ' + e.message + ' @ ' + (e.stack||'').split('\n').slice(1,3).join(' ')); } };

  // 1. Plain http on an internal address (no randomUUID)
  await step('http internal address shows the list', async () => {
    const { d, errors } = await open('http://10.1.2.3/work/', { secure: false });
    await waitFor(() => d.querySelectorAll('.row').length === 50, '50 rows on http');
    if (errors.length) throw Error(errors.join(' | '));
  });

  // 2. Full navigation on https, mirroring the 0.7.2 publish check
  const { w, d, fixture, errors } = await open('https://viewer.test/work/', { secure: true });
  await step('https list 50 rows', () => waitFor(() => d.querySelectorAll('.row').length === 50, '50 rows'));
  await step('page 2 → detail → back keeps TEST-51', async () => {
    click(d, '다음 →');
    await waitFor(() => d.querySelector('[data-work="TEST-51"]'), 'page 2');
    d.querySelector('[data-work="TEST-51"]').click();
    await waitFor(() => d.querySelector('h1')?.textContent === 'Selection', 'detail');
    w.history.back();
    await waitFor(() => d.querySelector('.selected')?.dataset.work === 'TEST-51', 'back selected');
  });
  await step('revision change keeps the selected Work (page 3)', async () => {
    fixture.rev = 2; click(d, '새로고침');
    await waitFor(() => d.querySelector('.selected')?.dataset.work === 'TEST-51' && d.querySelector('.pager').textContent.includes('3 페이지'), 'refind');
  });
  await step('search', async () => {
    d.querySelector('#search').value = 'Work 164'; click(d, '검색');
    await waitFor(() => d.querySelectorAll('.row').length === 1, 'one row');
  });
  await step('unbound detail message', async () => {
    fixture.mode = 'unbound'; d.querySelector('.row').click();
    await waitFor(() => d.querySelector('.warn')?.textContent.includes('실행 ID'), 'unbound');
    fixture.mode = 'ok'; w.history.back();
    await waitFor(() => d.querySelector('#search')?.value === 'Work 164', 'search kept');
  });
  await step('denied hides rows', async () => {
    fixture.mode = 'denied'; click(d, '새로고침');
    await waitFor(() => !d.querySelector('.row') && d.body.textContent.includes('접근 권한') && [...d.querySelectorAll('button')].some(b=>b.textContent==='다시 확인'), 'denied');
    fixture.mode = 'ok'; click(d, '다시 확인');
    await waitFor(() => d.querySelector('.row'), 'recovered');
  });
  await step('scope change on pageshow hides rows', async () => {
    fixture.scope = 'B'; const e = new w.Event('pageshow'); e.persisted = true; w.dispatchEvent(e);
    await waitFor(() => !d.querySelector('.row') && d.body.textContent.includes('접근 권한') && [...d.querySelectorAll('button')].some(b=>b.textContent==='다시 확인'), 'scope');
    click(d, '다시 확인'); await waitFor(() => d.querySelector('.row'), 'scope recovered');
  });
  await step('unsupported combination message', async () => {
    fixture.mode = 'unsupported';
    await waitFor(() => d.querySelector('.row'), 'list before unsupported'); click(d, '새로고침'); await waitFor(() => d.body.textContent.includes('미지원'), 'unsupported');
    fixture.mode = 'ok';
  });
  await step('logout clear empties the app', async () => {
    w.L1Workspace.clear();
    if (d.querySelector('#app').textContent) throw Error('not empty');
  });
  if (errors.length) results.push('FAIL page errors :: ' + errors.join(' | '));
  console.log(label + '\n' + results.join('\n'));
  process.exit(0);
})();
