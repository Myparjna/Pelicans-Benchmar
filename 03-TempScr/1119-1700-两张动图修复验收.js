// 1119-1700 CDP 验收：两张异常动图修复后在展厅中的真实显示
// 用法：TEST_URL=http://127.0.0.1:8137/index.html node 03-TempScr/1119-1700-两张动图修复验收.js
// 端口 9308，独立 userDataDir；验证结束由主流程关闭该 Chrome。
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 9308;
const BASE = process.env.TEST_URL || 'http://127.0.0.1:8137/index.html';
const ROOT = path.resolve(__dirname, '..');
const SHOT = path.join(ROOT, '02-TempFiles', '1119-1700-修复后卡片截图.png');
const TARGETS = ['gpt-6-1-sol', 'gpt-5-6-luna-codex'];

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

  // 渐进式渲染：轮询卡片数达到 51
  let cards = 0;
  for (let i = 0; i < 40; i++) {
    await wait(250);
    cards = await ev('document.querySelectorAll(".site-card").length');
    if (cards >= 51) break;
  }

  // 触发懒加载：把两张目标卡片滚入视口
  await ev(`(() => {
    const c = document.querySelector('[data-slug="gpt-5-6-luna-codex"].site-card');
    if (c) c.scrollIntoView({ block: 'center' });
    window.scrollTo(0, 0);
    return true;
  })()`);
  // 显式等待两张目标动图下载解码完成（线上禁缓存时并发较慢）
  let animsReady = false;
  for (let i = 0; i < 40; i++) {
    animsReady = await ev(`(() => {
      const slugs = ${JSON.stringify(TARGETS)};
      return slugs.every(slug => {
        const a = document.querySelector('.site-card[data-slug="' + slug + '"] .thumb-anim');
        return a && a.complete && a.naturalWidth > 0;
      });
    })()`);
    if (animsReady) break;
    await wait(300);
  }
  // 等待图标字体就绪，避免截到方框占位符
  await ev(`Promise.race([
    Promise.resolve(document.fonts.ready).then(() => true),
    new Promise(r => setTimeout(() => r(false), 3000)),
  ])`).catch(() => false);
  await wait(600);

  const result = await ev(`(() => {
    const out = {};
    for (const slug of ${JSON.stringify(TARGETS)}) {
      const card = document.querySelector('.site-card[data-slug="' + slug + '"]');
      if (!card) { out[slug] = { found: false }; continue; }
      const stat = card.querySelector('.thumb-static');
      const anim = card.querySelector('.thumb-anim');
      const wrap = card.querySelector('.thumb-wrap');
      const r = wrap && wrap.getBoundingClientRect();
      out[slug] = {
        found: true,
        static: stat ? {
          complete: stat.complete, w: stat.naturalWidth, h: stat.naturalHeight,
          src: stat.getAttribute('src'), loading: stat.getAttribute('loading'),
        } : null,
        anim: anim ? {
          complete: anim.complete, w: anim.naturalWidth, h: anim.naturalHeight,
          src: anim.getAttribute('src'), loading: anim.getAttribute('loading'),
        } : null,
        rect: r ? { w: Math.round(r.width), h: Math.round(r.height) } : null,
      };
    }
    return {
      cards: document.querySelectorAll('.site-card').length,
      title: document.title,
      subtitle: document.querySelector('.subtitle') && document.querySelector('.subtitle').textContent,
      targets: out,
    };
  })()`);

  // 截图首屏（含 GPT 分类两行卡片）
  await ev('window.scrollTo(0, 0)');
  await wait(400);
  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  fs.mkdirSync(path.dirname(SHOT), { recursive: true });
  fs.writeFileSync(SHOT, Buffer.from(shot.result.data, 'base64'));

  // 轻量回归：2D -> 3D -> 2D
  await ev(`document.querySelector('.mode-btn[data-mode="3d"]').click()`);
  await wait(600);
  const cards3d = await ev('document.querySelectorAll(".site-card").length');
  await ev(`document.querySelector('.mode-btn[data-mode="2d"]').click()`);
  await wait(900);
  const cards2dBack = await ev('document.querySelectorAll(".site-card").length');

  console.log(JSON.stringify({
    url: BASE,
    cards: result.cards,
    animsReady,
    title: result.title,
    subtitle: result.subtitle,
    targets: result.targets,
    modeRegression: { cards3d, cards2dBack },
    consoleErrors,
    failedRequests,
    screenshot: SHOT,
  }, null, 2));

  ws.close();
  process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
