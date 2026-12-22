'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const exec = require('node:util').promisify(require('node:child_process').execFile);
const { PNG } = require('pngjs');

const cli = path.resolve(__dirname, '../ui-design-verify/scripts/compare.cjs');
function setup(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'compare-ui-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const out = path.join(dir, 'output');
  const input = path.join(dir, 'cases.json');
  async function run(cases, expected = 0, version = 'v1') {
    fs.writeFileSync(input, JSON.stringify({ version, cases }));
    const r = await exec(process.execPath, [cli, input, out], { timeout: 60000 }).catch(e => e);
    assert.equal(r.code ?? 0, expected, r.stdout + r.stderr);
  }
  return { out, run, read: name => fs.readFileSync(path.join(out, name), 'utf8') };
}

async function serve(t) {
  const server = http.createServer((req, res) => {
    if (req.url === '/missing') return res.writeHead(404).end();
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.end(`<!doctype html><link rel="icon" href="data:,">
      <style>body{margin:0}#panel{width:20px;height:10px;background:${req.url === '/blue' ? 'blue' : 'red'}}</style>
      <button id="open" onclick="document.querySelector('#panel').hidden=false">Open</button>
      <div hidden id="panel"></div>
      <script>
        if (localStorage.getItem('visited')) throw Error('context reused');
        localStorage.setItem('visited', 'yes');
        if (location.pathname === '/error') throw TypeError('PRIVATE_DEBUG_VALUE');
      </script>`);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  return 'http://127.0.0.1:' + server.address().port;
}

function scene(base, id, url) {
  const reference = { url: base + '/red', ready: '#open', steps: [{ click: '#open' }, { visible: '#panel' }] };
  return { id, width: 320, height: 180, reference, actual: { ...reference, url: base + url } };
}

test('same and changed screens, identical capture conditions, no overwrite', async t => {
  const { out, run, read } = setup(t);
  const base = await serve(t);
  const cases = [scene(base, 'same', '/red'), scene(base, 'changed', '/blue')];
  await run(cases);
  const raw = read('results.json');
  const [same, changed] = JSON.parse(raw).cases;
  assert.equal(same.diff.changedPixels, 0);
  assert.equal(changed.diff.changedPixels, 200);
  assert.equal(changed.diff.ratio, 200 / (320 * 180));
  for (const c of [same, changed]) {
    for (const key of ['reference', 'actual', 'diff']) {
      const file = key + '/' + c.id + '.png';
      const image = PNG.sync.read(fs.readFileSync(path.join(out, file)));
      assert.deepEqual([image.width, image.height], [320, 180]);
      assert.ok(read('report.md').includes(file));
    }
  }
  assert.ok(read('report.md').includes('人工'));
  await run(cases, 2);
  assert.equal(read('results.json'), raw);
});

test('captures run errors without comparing invalid states and continues later cases', async t => {
  const { run, read } = setup(t);
  const base = await serve(t);
  const broken = scene(base, 'step', '/red');
  broken.actual.steps = [{ visible: 'button[' }];
  await run([scene(base, 'http', '/missing'), scene(base, 'js', '/error'), broken, scene(base, 'last', '/red')], 1);
  const [httpError, js, step, last] = JSON.parse(read('results.json')).cases;
  assert.match(httpError.actual.errors.join(), /404/);
  assert.match(js.actual.errors.join(), /TypeError/);
  assert.match(step.actual.errors.join(), /visible/);
  for (const c of [httpError, js, step]) assert.equal(c.diff, null);
  assert.equal(last.diff.changedPixels, 0);
  assert.ok(!(read('results.json') + read('report.md')).includes('PRIVATE_DEBUG_VALUE'));
});

test('rejects unsafe or invalid inputs before creating output', async t => {
  const { run, out } = setup(t);
  const c = scene('http://127.0.0.1', 'safe', '/red');
  await run([c], 2, 'v2');
  await run([], 2);
  await run([c, { ...c, id: 'SAFE' }], 2);
  for (const patch of [{ id: '../escape' }, { width: 0 }, { height: 1.2 }, { mask: 'body' }]) {
    await run([{ ...c, ...patch }], 2);
  }
  for (const patch of [{ url: 'file:///private' }, { url: 'https://foo:bar@localhost/' },
    { url: 'http://localhost/?token=private' }, { steps: [{ script: 'no' }] }, { ready: '' }]) {
    await run([{ ...c, reference: { ...c.reference, ...patch } }], 2);
  }
  assert.equal(fs.existsSync(out), false);
});
