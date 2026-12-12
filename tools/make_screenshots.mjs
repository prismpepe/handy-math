// README・取扱説明書用の画面写真を撮る（dist/HandyMath.exe を、一時の設定フォルダーで動かす）。
//   node tools/make_screenshots.mjs        → docs/images/HandyMath-*.png
// WebView2 の遠隔デバッグ（CDP）で、式を入れて撮る。利用者自身の設定（%APPDATA%）には触れない。
// 終わったら、起動した Math を、子プロセスごと止める（残すと、次のビルドで exe を上書きできない）。
import { spawn, execSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const PORT = 9373, W = 1300, H = 820;
const tmp = mkdtempSync(join(tmpdir(), 'hmshot_'));
const out = join(root, 'docs', 'images');
mkdirSync(out, { recursive: true });
const env = { ...process.env, APPDATA: tmp, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: `--remote-debugging-port=${PORT}` };
const proc = spawn(join(root, 'dist', 'HandyMath.exe'), [], { env, stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const stop = () => { try { execSync(`taskkill /PID ${proc.pid} /T /F`, { stdio: 'ignore' }); } catch { } };

let page = null;
for (let i = 0; i < 60 && !page; i++) {
  await sleep(500);
  try { page = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(p => p.type === 'page'); } catch { }
}
if (!page) { stop(); throw new Error('アプリに接続できません'); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r));
let id = 0; const wait = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result.result.value;
const until = async (expr, s = 20) => { for (let i = 0; i < s * 4; i++) { if (await ev(expr)) return true; await sleep(250); } return false; };
const shot = async name => {
  const r = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(join(out, `HandyMath-${name}.png`), Buffer.from(r.result.data, 'base64'));
  console.log('撮影:', name);
};
const setTex = async tex => { await ev(`mf.value = ${JSON.stringify(tex)}; onChange(); null`); await sleep(500); };
const tab = async k => { await ev(`document.querySelector('#tabs .tab[data-k=${JSON.stringify(k)}]').click(); null`); await sleep(500); };
const cat = async g => { await ev(`document.querySelector('#cats .cat[data-g=${JSON.stringify(g)}]').click(); null`); await sleep(500); };

try {
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await until('window.__ready === true', 30);
  await ev('document.getElementById("mf").blur(); null');

  // gallery: README の一覧用。メニュー（部品 10・公式 7・表 5）ごとに 1 枚（node tools/make_screenshots.mjs gallery）
  if (process.argv[2] === 'gallery') {
    const parts = [
      ['parts-basic', '基本', String.raw`x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}`],
      ['parts-sum', '総和・積分・極限', String.raw`\sum_{k=1}^{n} k = \frac{n(n+1)}{2}`],
      ['parts-bracket', '括弧', String.raw`\left\{ x \mid x > 0 \right\},\ \lVert v \rVert,\ \lfloor x \rfloor`],
      ['parts-ops', '演算・関係', String.raw`a \times b \neq c \div d,\quad x \leq y \approx z`],
      ['parts-func', '関数', String.raw`\sin^2\theta + \cos^2\theta = 1,\quad \log_2 8 = 3`],
      ['parts-set', '集合・論理', String.raw`A \cup B \subset C,\quad \forall x \in \mathbb{R},\ \exists y`],
      ['parts-arrow', '矢印', String.raw`A \Rightarrow B \iff C,\quad x \to \infty`],
      ['parts-deco', '装飾', String.raw`\hat{x},\ \bar{y},\ \vec{v},\ \dot{a},\ \tilde{z}`],
      ['parts-unit', '物理・単位', String.raw`F = ma,\quad 5\,\mathrm{kg\cdot m/s^2}`],
      ['parts-greek', 'ギリシャ文字', String.raw`\alpha + \beta = \gamma,\quad \Delta\theta = \omega t`],
    ];
    for (const [name, key, tex] of parts) { await cat('部品'); await setTex(tex); await tab(key); await ev('document.getElementById("mf").blur(); null'); await shot(name); }
    const forms = [['formulas-algebra', '代数・方程式'], ['formulas-calculus', '微分・積分'], ['formulas-trig', '三角関数'], ['formulas-series', '数列・級数'], ['formulas-stats', '確率・統計'], ['formulas-linalg', '線形代数'], ['formulas-physics', '物理']];
    for (const [name, key] of forms) {
      await cat('公式・例'); await tab('f:' + key); await setTex('');
      await ev(`document.querySelector('#items .item').click(); null`); await sleep(700);
      await ev('document.getElementById("mf").blur(); null'); await shot(name);
    }
    const tables = [
      ['table-matrix', 'matrix', 3, [['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9']]],
      ['table-augmented', 'augmented', 2, [['2', '1', '5'], ['1', '-1', '1']]],
      ['table-system', 'system', 2, [['2x + y = 5'], ['x - y = 1']]],
      ['table-cases', 'cases', 2, [['x^2', 'x ≥ 0'], ['-x', 'x < 0']]],
      ['table-aligned', 'aligned', 2, [['(x+1)^2', '= x^2 + 2x + 1'], ['', '= (x+1)(x+1)']]],
    ];
    for (const [name, key, rows, data] of tables) {
      await setTex(''); await cat('表から作る'); await tab('tbl:' + key);
      await ev(`(() => { const r = document.getElementById('tblRows'); r.value = ${rows}; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')); })(); null`); await sleep(400);
      await ev(`${JSON.stringify(data)}.forEach((r, y) => r.forEach((v, x) => { const e = document.querySelector('#grid input[data-r="' + y + '"][data-c="' + x + '"]'); if (e) { e.value = v; e.dispatchEvent(new Event('input')); } })); null`);
      await sleep(600);
      await ev(`document.getElementById('tblInsert').click(); null`); await sleep(600);
      await ev('document.getElementById("mf").blur(); null'); await shot(name);
    }
    stop(); process.exit(0);
  }

  // 1. 部品と、式（解の公式）
  await setTex(String.raw`x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}`);
  await tab('基本');
  await shot('main');

  // 2. 部品（総和・積分・極限）
  await setTex(String.raw`\sum_{k=1}^{n} k = \frac{n(n+1)}{2}`);
  await tab('総和・積分・極限');
  await shot('parts');

  // 3. 公式・例
  await cat('公式・例');
  await setTex(String.raw`\int_{0}^{\infty} e^{-x^2}\,dx = \frac{\sqrt{\pi}}{2}`);
  await shot('formulas');

  // 4. 表から作る（行列）
  await cat('表から作る');
  await ev(`[['1','2','3'],['4','5','6'],['7','8','9']].forEach((r, y) => r.forEach((v, x) => { const e = document.querySelector('#grid input[data-r="' + y + '"][data-c="' + x + '"]'); e.value = v; e.dispatchEvent(new Event('input')); })); null`);
  await sleep(600);
  await shot('table');

  // 4c. 部品を探す（検索）
  await cat('部品');
  await ev(`document.getElementById('tabSearch').value = '積分'; onSearch(); null`);
  await sleep(600);
  await shot('search');
  await ev(`document.getElementById('tabSearch').value = ''; onSearch(); null`);

  // 5. 空欄の警告と、選んだ部分を部品へ入れる
  await cat('部品');
  await tab('基本');
  await setTex('');
  await ev(`insertTex('\\\\frac{□}{□}'); null`);
  await sleep(500);
  await shot('placeholder');

  // 6. 「★ よく使う」
  await ev(`toggleFav('分数'); toggleFav('平方根（ルート）'); toggleFav('定積分'); null`);
  await sleep(500);
  await cat('★ よく使う');
  await setTex(String.raw`\frac{1}{\sqrt{2\pi}}\int_{-\infty}^{\infty} e^{-x^2/2}\,dx = 1`);
  await shot('fav');
} catch (e) {
  console.error('失敗:', e.message);
} finally {
  stop();
  process.exit(0);
}
