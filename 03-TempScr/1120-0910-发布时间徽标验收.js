// 1120-0910 CDP 验收：知识截止徽标换成发布时间（OpenRouter created）
// 用法：TEST_URL=http://127.0.0.1:8137/index.html node 03-TempScr/1120-0910-发布时间徽标验收.js
// 端口 9310，userDataDir=02-TempFiles/chrome-profile-鹈鹕展厅校验-9310；结束由主流程关闭 Chrome。
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 9310;
const BASE = process.env.TEST_URL || 'http://127.0.0.1:8137/index.html';
const ROOT = path.resolve(__dirname, '..');
const SHOT = path.join(ROOT, '02-TempFiles', '1120-0910-发布时间首屏.png');
const NO_PUBLISHED = ['kimi-k2-8', 'seed-2-1-pro-0915', 'doubao-expert'];

const wait = ms => new Promise(r => setTimeout(r, ms));
const getJSON = url => new Promise((res, rej) => {
  http.get(url, r => {
    let d = '';
    r.on('data', c => d += c);
    r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } });
  }).on('error', rej);
});

(async () => {
  const tabs = await getJSON(`http://127.0.0.1:${PORT}/json`);
  const tab = tabs.find(t => t.type === 'page');
  if (!tab) throw new Error('没有可用 page tab');
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  let id = 0;
  const pending = {};
  const consoleErrors = [];
  const sourcePageErrors = [];  // 被展示页面（sites/*.html）自身 JS 报错，按展厅铁律不修改
  const failedRequests = [];

  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pending[m.id]) { pending[m.id](m); delete pending[m.id]; return; }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      consoleErrors.push(m.params.args.map(a => a.value || a.description).join(' '));
    }
    if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      const desc = d.exception && d.exception.description ? d.exception.description : d.text;
      if (/\/sites\/[^/]+\.html/.test(d.url || '')) {
        const slug = (d.url || '').match(/\/sites\/([^/]+)\.html/)[1];
        sourcePageErrors.push({ slug, line: d.lineNumber + 1, text: desc.split('\n')[0] });
      } else {
        consoleErrors.push(desc);
      }
    }
    if (m.method === 'Network.loadingFailed' && !m.params.canceled) {
      failedRequests.push(m.params.errorText);
    }
  });
  await new Promise(r => ws.addEventListener('open', r, { once: true }));
  const send = (method, params = {}) => new Promise(res => {
    const i = ++id;
    pending[i] = res;
    ws.send(JSON.stringify({ id: i, method, params }));
  });
  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.text);
    return r.result.result.value;
  };

  await send('Runtime.enable');
  await send('Page.enable');
  await send('Network.enable');
  await send('Network.setCacheDisabled', { cacheDisabled: true });
  await send('Emulation.setDeviceMetricsOverride', {
    width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false,
  });
  await send('Page.navigate', { url: BASE });

  let cards = 0;
  for (let i = 0; i < 40; i++) {
    await wait(250);
    cards = await ev('document.querySelectorAll(".site-card").length');
    if (cards >= 52) break;
  }
  await ev(`Promise.race([
    Promise.resolve(document.fonts.ready).then(() => true),
    new Promise(r => setTimeout(() => r(false), 3000)),
  ])`).catch(() => false);
  // 让首屏动图解码完成，避免截图时空白
  for (let i = 0; i < 20; i++) {
    const ok = await ev(`(() => {
      const c = document.querySelector('.site-card[data-slug="gemini-4-neon"]');
      return c && [...c.querySelectorAll('img')].every(im => im.complete && im.naturalWidth > 0);
    })()`);
    if (ok) break;
    await wait(300);
  }
  await wait(400);

  const result = await ev(`(() => {
    const all = [...document.querySelectorAll('.site-card')];
    const badges = [...document.querySelectorAll('.card-meta .published-badge')];
    const first = document.querySelector('.site-card[data-slug="gemini-4-neon"]');
    const metaText = first ? first.querySelector('.card-meta').textContent.replace(/\s+/g, ' ').trim() : '';
    const missing = ${JSON.stringify(NO_PUBLISHED)}.map(slug => {
      const c = document.querySelector('.site-card[data-slug="' + slug + '"]');
      return { slug, found: !!c, publishedBadge: c ? !!c.querySelector('.published-badge') : null };
    });
    return {
      cards: all.length,
      title: document.title,
      heroDate: document.querySelector('h1') && document.querySelector('h1').textContent,
      subtitle: document.querySelector('.subtitle') && document.querySelector('.subtitle').textContent,
      firstCategory: document.querySelector('.category-name') && document.querySelector('.category-name').textContent,
      publishedBadgeCount: badges.length,
      firstCardMeta: metaText,
      firstBadgeTexts: first ? [...first.querySelectorAll('.card-meta span')].map(x => x.textContent.trim()) : [],
      sampleBadgeTexts: badges.slice(0, 5).map(b => b.textContent.trim()),
      legacyCutoffBadges: document.querySelectorAll('.cutoff-badge').length,
      galleryHas截止: document.querySelector('#gallery, .gallery, main') ?
        /截止|知识截止/.test((document.querySelector('#gallery') || document.querySelector('main') || document.body).innerText) : null,
      missing,
      overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
    };
  })()`);

  // 查看器：有发布时间 / 无发布时间 两种情况
  await ev(`document.querySelector('.site-card[data-slug="gemini-4-neon"]').click()`);
  await wait(600);
  const viewerWith = await ev(`(() => {
    const e = document.getElementById('viewerPublished');
    return e ? { text: e.textContent, display: e.style.display, cls: e.className } : null;
  })()`);
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
  await wait(250);
  await ev(`document.querySelector('.site-card[data-slug="kimi-k2-8"]').click()`);
  await wait(600);
  const viewerWithout = await ev(`(() => {
    const e = document.getElementById('viewerPublished');
    return e ? { text: e.textContent, display: e.style.display } : null;
  })()`);
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
  await wait(250);

  await ev('window.scrollTo(0, 0)');
  await wait(400);
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.mkdirSync(path.dirname(SHOT), { recursive: true });
  fs.writeFileSync(SHOT, Buffer.from(shot.result.data, 'base64'));

  // 2D -> 3D -> 2D
  await ev(`document.querySelector('.mode-btn[data-mode="3d"]').click()`);
  await wait(700);
  const d3 = await ev(`({
    cards: document.querySelectorAll('.site-card').length,
    published: document.querySelectorAll('.card-meta .published-badge').length,
    sample: [...document.querySelectorAll('.card-meta .published-badge')].slice(0,3).map(b => b.textContent.trim())
  })`);
  await ev(`document.querySelector('.mode-btn[data-mode="2d"]').click()`);
  await wait(900);
  const cards2dBack = await ev('document.querySelectorAll(".site-card").length');

  console.log(JSON.stringify({
    url: BASE,
    ...result,
    viewerWith,
    viewerWithout,
    mode3d: d3,
    cards2dBack,
    consoleErrors,
    sourcePageErrors,
    failedRequests,
    screenshot: SHOT,
  }, null, 2));

  ws.close();
  process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
