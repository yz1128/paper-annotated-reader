#!/usr/bin/env node
/*
 * 把 build 出来的 html 预渲染成静态 DOM，并剥离数据脚本与渲染脚本。
 *
 * 用法: node prerender.js "C:/path/to/reader.html"
 *
 * 为什么预渲染：JS 被禁 / CSP 收紧 / 内嵌查看器不执行脚本时，
 * 纯 JS 渲染的页面整页空白，看起来像文件损坏。
 *
 * 关键设计：这里不重写一份渲染逻辑，而是在最小 DOM 桩里**执行模板自带的
 * render-src**。预览与交付共用同一份渲染代码，不会再出现「预览有、交付没有」。
 */
const fs = require('fs');
const vm = require('vm');

const P = process.argv[2];
if (!P) { console.error('usage: node prerender.js <file.html>'); process.exit(1); }
let html = fs.readFileSync(P, 'utf8');

const dataM = html.match(/<script id="data-src">([\s\S]*?)<\/script>/);
const renderM = html.match(/<script id="render-src">([\s\S]*?)<\/script>/);
if (!dataM) {
  console.error(html.includes('class="pair"')
    ? 'SKIP 已经是预渲染过的文件（没有 data-src）'
    : 'FAIL 没有 <script id="data-src">：先跑 build-from-data.js');
  process.exit(html.includes('class="pair"') ? 0 : 1);
}
if (!renderM) { console.error('FAIL 没有 <script id="render-src">'); process.exit(1); }

function makeDom() {
  const store = { content: '', preq: '' };
  const node = id => ({
    id,
    get innerHTML() { return store[id]; },
    set innerHTML(v) { store[id] = v; },
    insertAdjacentHTML(_pos, v) { store[id] += v; },
    appendChild() { throw new Error('模板渲染脚本不应使用 appendChild'); },
  });
  const documentElement = {
    attrs: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return this.attrs[k]; },
  };
  return {
    store,
    document: {
      documentElement,
      getElementById(id) { return node(id); },
      querySelectorAll() { return []; },
      addEventListener() {},
    },
    window: { addEventListener() {} },
  };
}

const dom = makeDom();
const ctx = vm.createContext({ document: dom.document, window: dom.window, console });
try {
  vm.runInContext(
    dataM[1] + '\n' + renderM[1] + '\n;globalThis.__DATA = DATA; globalThis.__LANG = LANG;',
    ctx, { filename: 'render-src' }
  );
} catch (e) {
  console.error('FAIL 渲染脚本执行失败: ' + e.message);
  process.exit(1);
}

const DATA = ctx.__DATA;
const nBlocks = DATA.reduce((n, s) => n + s.blocks.length, 0);
const nStops = DATA.reduce((n, s) => n + s.blocks.filter(b => b.stop).length + (s.stop ? 1 : 0), 0);

html = html.replace('<div id="content"></div>', () => `<div id="content">\n${dom.store.content}</div>`);
html = html.replace(/<div id="preq"[^>]*><\/div>/,
  () => `<div id="preq" class="preq">${dom.store.preq}</div>`);
html = html.replace(/data-lang="[^"]*"/, () => `data-lang="${ctx.__LANG}"`);

const links = DATA.map(s => `<a href="#${s.id}">${s.title}</a>`).join('');
html = html.replace(/<div class="chapters-in">[\s\S]*?<\/div>/,
  () => `<div class="chapters-in">${links}<a href="#s-skeleton">论证总览</a></div>`);

html = html.replace(/全文\s*\d+\s*段/g, () => `全文 ${nBlocks} 段`);
html = html.replace(/<script id="data-src">[\s\S]*?<\/script>\n?/, '');
html = html.replace(/<script id="render-src">[\s\S]*?<\/script>\n?/, '');

if (/__[A-Z0-9]+__/.test(html)) console.error('WARN 仍有 __占位__ 残留，verify.py 会判 fail');

fs.writeFileSync(P, html, 'utf8');
console.log(`prerendered ${P}`);
console.log(`sections=${DATA.length} blocks=${nBlocks} stops=${nStops} lang=${ctx.__LANG} bytes=${Buffer.byteLength(html, 'utf8')}`);
console.log('NEXT: python scripts/verify.py "<html>" <data.js>');
