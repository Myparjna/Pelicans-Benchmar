// 1119-1720 CDP 验收：Gemini 4 Neon 收录 + Gemini 分组前置到 GPT 之前
// 用法：TEST_URL=http://127.0.0.1:8137/index.html node 03-TempScr/1119-1720-Gemini4Neon收录验收.js
// 端口 9309，独立 userDataDir；验证结束由主流程关闭该 Chrome。
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 9309;
const BASE = process.env.TEST_URL || 'http://127.0.0.1:8137/index.html';
const ROOT = path.resolve(__dirname, '..');
const SHOT = path.join(ROOT, '02-TempFiles', '1119-1720-Gemini4Neon首屏.png');
const SLUG = 'gemini-4-neon';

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
  const failedRequests = [];

  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pending[m.id]) { pending[m.id](m); delete pending[m.id]; return; }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      consoleErrors.push(m.params.args.map(a => a.value || a.description).join(' '));
    }
    if (m.method === 'Runtime.exceptionThrown') {
      consoleErrors.push(m.params.exceptionDetails.text);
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

  // 渐进式渲染：轮询卡片数达到 52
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

  // 首屏新卡片在视口内；显式等待缩略图（含动画）下载解码完成
  let imgsReady = false;
  for (let i = 0; i < 30; i++) {
    imgsReady = await ev(`(() => {
      const c = document.querySelector('.site-card[data-slug="${SLUG}"]');
      if (!c) return false;
      return [...c.querySelectorAll('img')].every(im => im.complete && im.naturalWidth > 0);
    })()`);
    if (imgsReady) break;
    await wait(300);
  }
  await wait(500);

  const result = await ev(`(() => {
    const sections = [...document.querySelectorAll('.category-section')];
    const firstTitle = sections[0] && sections[0].querySelector('.category-name');
    const card = document.querySelector('.site-card[data-slug="${SLUG}"]');
    const firstCard = document.querySelector('.site-card');
    const chips = [...document.querySelectorAll('.filter-chip')].map(c => c.dataset.category);
    const info = card ? {
      slug: card.dataset.slug,
      title: card.querySelector('.card-title') && card.querySelector('.card-title').textContent,
      file: card.querySelector('.card-file') && card.querySelector('.card-file').textContent,
      score: card.querySelector('.star-score') && card.querySelector('.star-score').textContent,
      fullStars: [...card.querySelectorAll('.star .fill')].filter(f => parseFloat(f.style.width) >= 99.9).length,
      staticSrc: card.querySelector('.thumb-static') && card.querySelector('.thumb-static').getAttribute('src'),
      animSrc: card.querySelector('.thumb-anim') && card.querySelector('.thumb-anim').getAttribute('src'),
      imgs: [...card.querySelectorAll('img')].map(im => ({ ok: im.complete && im.naturalWidth > 0, w: im.naturalWidth, h: im.naturalHeight })),
    } : null;
    return {
      cards: document.querySelectorAll('.site-card').length,
      title: document.title,
      heroDate: document.querySelector('h1') && document.querySelector('h1').textContent,
      subtitle: document.querySelector('.subtitle') && document.querySelector('.subtitle').textContent,
      firstCategory: firstTitle && firstTitle.textContent,
      secondCategory: sections[1] && sections[1].querySelector('.category-name') && sections[1].querySelector('.category-name').textContent,
      firstCardSlug: firstCard && firstCard.dataset.slug,
      chips: chips.slice(0, 5),
      chipTotal: chips.length,
      info,
      overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
    };
  })()`);

  // 查看器：点击新卡片，读取当前帧指向的页面
  await ev(`document.querySelector('.site-card[data-slug="${SLUG}"]').click()`);
  await wait(700);
  const viewer = await ev(`(() => {
    const f = document.querySelector('.viewer-frame-doc.is-current');
    const t = document.querySelector('#viewerTitle') || document.querySelector('.viewer-title');
    return { src: f ? (f.getAttribute('src') || '') : null, title: t ? t.textContent : null };
  })()`);
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
  await wait(250);

  // 首屏截图
  await ev('window.scrollTo(0, 0)');
  await wait(400);
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.mkdirSync(path.dirname(SHOT), { recursive: true });
  fs.writeFileSync(SHOT, Buffer.from(shot.result.data, 'base64'));

  // 轻量回归：2D -> 3D -> 2D
  await ev(`document.querySelector('.mode-btn[data-mode="3d"]').click()`);
  await wait(700);
  const cards3d = await ev('document.querySelectorAll(".site-card").length');
  await ev(`document.querySelector('.mode-btn[data-mode="2d"]').click()`);
  await wait(900);
  const cards2dBack = await ev('document.querySelectorAll(".site-card").length');

  console.log(JSON.stringify({
    url: BASE,
    cards,
    imgsReady,
    ...result,
    viewer,
    modeRegression: { cards3d, cards2dBack },
    consoleErrors,
    failedRequests,
    screenshot: SHOT,
  }, null, 2));

  ws.close();
  process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
