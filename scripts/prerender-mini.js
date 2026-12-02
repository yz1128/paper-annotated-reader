#!/usr/bin/env node
/*
 * mini 模板专用预渲染：执行模板自带的 render-src，把结果写成静态 DOM，再剥离脚本。
 *
 * 用法: node prerender-mini.js "C:/path/to/mini.html"
 *
 * 与 prerender.js 同一条思路：不重写渲染逻辑，跑模板里那一份，
 * 保证「预览有、交付没有」这类分叉不会出现。
 */
const fs = require('fs');
const vm = require('vm');

const P = process.argv[2];
if (!P) { console.error('usage: node prerender-mini.js <file.html>'); process.exit(1); }
let html = fs.readFileSync(P, 'utf8');

const dataM = html.match(/<script id="data-src">([\s\S]*?)<\/script>/);
const renderM = html.match(/<script id="render-src">([\s\S]*?)<\/script>/);
if (!dataM) {
  const done = /<div id="mini-body">\s*<section/.test(html);
  console.error(done ? 'SKIP 已经是预渲染过的文件（没有 data-src）'
                     : 'FAIL 没有 <script id="data-src">：先跑 build-mini.js');
  process.exit(done ? 0 : 1);
}
if (!renderM) { console.error('FAIL 没有 <script id="render-src">'); process.exit(1); }

function makeDom() {
  const store = {};
  const node = id => (store[id] = store[id] || {
    id,
    get innerHTML() { return store['__v_' + id] || ''; },
    set innerHTML(v) { store['__v_' + id] = v; },
    insertAdjacentHTML(_pos, v) { store['__v_' + id] = (store['__v_' + id] || '') + v; },
    appendChild() { throw new Error('渲染脚本不应使用 appendChild'); },
  });
  return {
    store,
    document: {
      documentElement: { attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k]; } },
      getElementById: node,
      querySelectorAll() { return []; },
      addEventListener() {},
    },
    window: { addEventListener() {}, scrollTo() {} },
  };
}

const dom = makeDom();
const ctx = vm.createContext({ document: dom.document, window: dom.window, console });
try {
  vm.runInContext(dataM[1] + '\n' + renderM[1] + '\n;globalThis.__DATA = DATA;', ctx, { filename: 'render-src' });
} catch (e) {
  console.error('FAIL 渲染脚本执行失败: ' + e.message);
  process.exit(1);
}

const DATA = ctx.__DATA || [];
const bodyHtml = dom.store['__v_mini-body'] || '';
const tocHtml = dom.store['__v_toc-in'] || '';

if (!bodyHtml.trim()) { console.error('FAIL 渲染结果为空：检查 DATA 与 blockHtml'); process.exit(1); }

html = html.replace(/<div id="mini-body"><\/div>/, () => `<div id="mini-body">\n${bodyHtml}\n</div>`);
html = html.replace(/<div class="toc-in" id="toc-in"><\/div>/, () => `<div class="toc-in" id="toc-in">${tocHtml}</div>`);
html = html.replace(/<script id="data-src">[\s\S]*?<\/script>\n?/, '');
html = html.replace(/<script id="render-src">[\s\S]*?<\/script>\n?/, '');

if (/__[A-Z0-9_]+__/.test(html)) console.error('WARN 仍有 __占位__ 残留，verify-mini.py 会判 fail');

const nBlocks = DATA.reduce((n, s) => n + (s.blocks || []).length, 0);
fs.writeFileSync(P, html, 'utf8');
console.log(`prerendered ${P}`);
console.log(`sections=${DATA.length} blocks=${nBlocks} bytes=${Buffer.byteLength(html, 'utf8')}`);
console.log('NEXT: python scripts/verify-mini.py "' + P + '" <data.js>');
