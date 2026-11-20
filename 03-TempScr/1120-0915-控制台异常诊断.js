// 1120-0915 定位「Uncaught」异常来源：复现验收流程并打印完整 exceptionDetails / console error
// 用法：node 03-TempScr/1120-0915-控制台异常诊断.js （Chrome 9310 需已启动）
const http = require('http');
const PORT = 9310;
const wait = ms => new Promise(r => setTimeout(r, ms));
const getJSON = url => new Promise((res, rej) => {
  http.get(url, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const tabs = await getJSON(`http://127.0.0.1:${PORT}/json`);
  const tab = tabs.find(t => t.type === 'page');
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  let id = 0;
  const pending = {};
  const events = [];
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pending[m.id]) { pending[m.id](m); delete pending[m.id]; return; }
    if (m.method === 'Runtime.exceptionThrown') {
      events.push({ type: 'exception', detail: m.params.exceptionDetails });
    }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      events.push({ type: 'console.error', args: m.params.args, stack: m.params.stackTrace });
    }
  });
  await new Promise(r => ws.addEventListener('open', r, { once: true }));
  const send = (method, params = {}) => new Promise(res => {
    const i = ++id; pending[i] = res; ws.send(JSON.stringify({ id: i, method, params }));
  });
  const ev = async expr => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    return r.result && r.result.result ? r.result.result.value : null;
  };
  await send('Runtime.enable');
  await send('Page.enable');
  await send('Network.setCacheDisabled', { cacheDisabled: true });
  await send('Page.navigate', { url: 'http://127.0.0.1:8137/index.html' });
  await wait(2500);
  await ev(`document.querySelector('.site-card[data-slug="gemini-4-neon"]').click()`);
  await wait(900);
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
  await wait(400);
  await ev(`document.querySelector('.site-card[data-slug="kimi-k2-8"]').click()`);
  await wait(900);
  await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))`);
  await wait(600);
  console.log('异常/错误事件数:', events.length);
  events.forEach((e, i) => {
    console.log('--- #' + (i + 1), e.type, '---');
    if (e.type === 'exception') {
      const d = e.detail;
      console.log('text:', d.text);
      console.log('url:', d.url, 'line:', d.lineNumber, 'col:', d.columnNumber);
      console.log('exception:', d.exception && (d.exception.description || d.exception.value));
    } else {
      console.log('args:', e.args.map(a => a.value || a.description || a.type).join(' | '));
      console.log('stack:', e.stack ? JSON.stringify(e.stack.callFrames.slice(0, 3)) : 'none');
    }
  });
  ws.close();
  process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
