#!/usr/bin/env node
/*
 * mini 数据文件 → 待预渲染 html
 *
 * 用法: node build-mini.js <data.js> <out.html>
 *
 * 契约（样例见 templates/example-mini.js）：
 *   const META = {title, sub?, kicker?, meta?, source?, stamp?}
 *   const DATA = [{id:'s-xxx', title, note?, blocks:[...]}]
 *   const FIGS = {key:{file, alt, cap, note?}}        可选
 *
 * blocks[].type（缺省 p）：
 *   p        {md}
 *   cards    {cols?, items:[{h, md, tag?}]}
 *   table    {head:[], rows:[[]], caption?, align?:['num'|'']}
 *   timeline {items:[{when?, h, md}]}
 *   callout  {tone?:'info'|'warn'|'good', h?, md}
 *   code     {code}
 *   figure   {key}
 *
 * 校验失败直接退出，不生成半成品；错误一次列全。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [DATA_PATH, OUT] = process.argv.slice(2);
if (!DATA_PATH || !OUT) {
  console.error('usage: node build-mini.js <data.js> <out.html>');
  process.exit(1);
}
const TPL = path.join(__dirname, '..', 'templates', 'mini-page.html');

const TYPES = new Set(['p', 'cards', 'table', 'timeline', 'callout', 'code', 'figure']);
const TONES = new Set(['info', 'warn', 'good']);

function loadData(file) {
  const src = fs.readFileSync(file, 'utf8');
  if (/<\/script/i.test(src)) throw new Error('数据文件里不能出现 </script');
  const ctx = vm.createContext({});
  vm.runInContext(
    src + '\n;globalThis.__o = {'
      + ' META: typeof META === "undefined" ? {} : META,'
      + ' DATA: typeof DATA === "undefined" ? [] : DATA,'
      + ' FIGS: typeof FIGS === "undefined" ? {} : FIGS};',
    ctx, { filename: file }
  );
  return ctx.__o;
}

const errs = [];
const E = m => errs.push(m);
const has = v => typeof v === 'string' && v.trim().length > 0;

function validate(d) {
  const m = d.META || {};
  if (!has(m.title)) E('META 缺 title');
  ['sub', 'kicker', 'meta', 'source', 'stamp'].forEach(k => {
    if (m[k] != null && typeof m[k] !== 'string') E(`META.${k} 必须是字符串`);
  });
  Object.keys(m).forEach(k => {
    if (!['title', 'sub', 'kicker', 'meta', 'source', 'stamp', 'hero_kicker'].includes(k)) {
      E(`META 有未知键 ${k}（允许：title/sub/kicker/hero_kicker/meta/source/stamp）`);
    }
  });

  if (!Array.isArray(d.DATA) || !d.DATA.length) { E('DATA 为空'); return {}; }
  if (d.DATA.length > 40) E(`DATA 有 ${d.DATA.length} 节，超过 40 节上限（拆成多页）`);

  const ids = [];
  const stats = { sections: d.DATA.length, blocks: 0, cards: 0, tables: 0, timelines: 0, figures: 0, chars: 0 };
  const figKeys = (d.FIGS && typeof d.FIGS === 'object') ? Object.keys(d.FIGS) : [];
  const figUsed = new Set();

  d.DATA.forEach((sec, si) => {
    const sw = `第${si + 1}节(${sec.id || '无id'})`;
    if (!has(sec.id) || !/^s-[a-z0-9-]+$/.test(sec.id)) E(`${sw}: 节 id 必须是 s-xxx（小写字母数字连字符）`);
    else if (ids.includes(sec.id)) E(`${sw}: 节 id 重复`);
    else ids.push(sec.id);
    if (!has(sec.title)) E(`${sw}: 缺 title`);
    if (!Array.isArray(sec.blocks) || !sec.blocks.length) { E(`${sw}: blocks 为空`); return; }

    sec.blocks.forEach((b, bi) => {
      const bw = `${sw}[${bi + 1}]`;
      stats.blocks++;
      const t = b.type || 'p';
      if (!TYPES.has(t)) { E(`${bw}: 未知 type「${t}」（可用：${[...TYPES].join('/')}）`); return; }
      if (b.md != null) stats.chars += String(b.md).length;

      const needMd = () => {
        if (!has(b.md)) E(`${bw}(${t}): 缺 md`);
      };
      if (t === 'p') needMd();
      else if (t === 'cards') {
        stats.cards += (b.items || []).length;
        if (!Array.isArray(b.items) || !b.items.length) E(`${bw}(cards): items 为空`);
        else if (b.items.length > 8) E(`${bw}(cards): ${b.items.length} 张卡，超过 8（改用表格或分节）`);
        else b.items.forEach((it, i) => {
          if (!has(it.h)) E(`${bw}(cards)[${i + 1}]: 缺 h`);
          if (!has(it.md)) E(`${bw}(cards)[${i + 1}]: 缺 md`);
          else stats.chars += String(it.md).length;
        });
        if (b.cols != null && ![2, 3, 4].includes(Number(b.cols))) E(`${bw}(cards): cols 只能是 2/3/4`);
      } else if (t === 'table') {
        stats.tables++;
        if (!Array.isArray(b.head) || !b.head.length) E(`${bw}(table): 缺 head`);
        if (!Array.isArray(b.rows) || !b.rows.length) E(`${bw}(table): rows 为空`);
        if (Array.isArray(b.head) && Array.isArray(b.rows)) {
          b.rows.forEach((r, i) => {
            if (!Array.isArray(r)) E(`${bw}(table) 第${i + 1}行: 不是数组`);
            else if (r.length !== b.head.length) E(`${bw}(table) 第${i + 1}行: ${r.length} 列 ≠ 表头 ${b.head.length} 列`);
          });
          if (b.align && b.align.length !== b.head.length) E(`${bw}(table): align 长度须等于 head 列数`);
        }
      } else if (t === 'timeline') {
        stats.timelines++;
        if (!Array.isArray(b.items) || !b.items.length) E(`${bw}(timeline): items 为空`);
        else b.items.forEach((it, i) => {
          if (!has(it.h)) E(`${bw}(timeline)[${i + 1}]: 缺 h`);
          if (!has(it.md)) E(`${bw}(timeline)[${i + 1}]: 缺 md`);
          else stats.chars += String(it.md).length;
        });
      } else if (t === 'callout') {
        needMd();
        if (b.tone != null && !TONES.has(b.tone)) E(`${bw}(callout): tone 只能是 info/warn/good`);
      } else if (t === 'code') {
        if (!has(b.code)) E(`${bw}(code): 缺 code`);
        stats.chars += String(b.code || '').length;
      } else if (t === 'figure') {
        stats.figures++;
        if (!has(b.key)) E(`${bw}(figure): 缺 key`);
        else if (!figKeys.includes(b.key)) E(`${bw}(figure): key「${b.key}」在 FIGS 里不存在`);
        else figUsed.add(b.key);
      }
    });
  });

  figKeys.forEach(k => {
    const f = d.FIGS[k] || {};
    if (!has(f.file) && !has(f.url)) E(`FIGS.${k} 缺 file（本地内联）或 url（外链图床）`);
    if (has(f.url) && !/^https:\/\//i.test(f.url)) E(`FIGS.${k}.url 必须是 https 外链：${f.url}`);
    if (!has(f.alt)) E(`FIGS.${k} 缺 alt（无障碍与门禁都要）`);
    if (!has(f.cap)) E(`FIGS.${k} 缺 cap（图注）`);
    if (!figUsed.has(k)) E(`FIGS.${k} 定义了但没有任何 figure 块引用`);
  });

  // 常见的 Markdown 误用：整段塞 HTML 会绕过渲染器
  const raw = JSON.stringify(d.DATA);
  if (/<div\b|<p\b|<table\b/i.test(raw)) E('DATA 里出现块级 HTML 标签；mini 只接受 md，排版交给渲染器');
  return stats;
}

function loadFigs(d) {
  const figs = (d.FIGS && typeof d.FIGS === 'object') ? d.FIGS : {};
  const keys = Object.keys(figs);
  if (!keys.length) return { js: 'const FIGS_IN = {};', count: 0, bytes: 0 };
  const dir = path.dirname(DATA_PATH);
  const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
                 '.webp': 'image/webp', '.gif': 'image/gif', '.svg': 'image/svg+xml' };
  const out = {};
  let bytes = 0;
  for (const k of keys) {
    const f = figs[k] || {};
    if (has(f.url)) {
      out[k] = { src: String(f.url), alt: String(f.alt), cap: String(f.cap), note: String(f.note || '') };
      continue;
    }
    const abs = path.isAbsolute(f.file) ? f.file : path.join(dir, f.file);
    if (!fs.existsSync(abs)) { E(`FIGS.${k} 文件不存在：${abs}`); continue; }
    const mime = MIME[path.extname(abs).toLowerCase()] || 'image/png';
    const b64 = fs.readFileSync(abs).toString('base64');
    bytes += b64.length;
    out[k] = { src: `data:${mime};base64,${b64}`, alt: String(f.alt), cap: String(f.cap), note: String(f.note || '') };
  }
  return { js: 'const FIGS_IN = ' + JSON.stringify(out) + ';', count: Object.keys(out).length, bytes };
}

try {
  const d = loadData(DATA_PATH);
  const stats = validate(d) || {};
  if (!errs.length) {
    let tpl = fs.readFileSync(TPL, 'utf8');
    const src = fs.readFileSync(DATA_PATH, 'utf8').trim();
    const figPack = loadFigs(d);
    tpl = tpl.replace(/<script id="data-src">[\s\S]*?<\/script>/,
      () => `<script id="data-src">\n${src}\n${figPack.js}\n</script>`);

    const M = d.META || {};
    const repl = {
      __TITLE__: M.title || '',
      __SUB__: M.sub || '',
      __KICKER__: M.kicker || '',
      __HERO_KICKER__: M.hero_kicker || '',
      __META__: M.meta || '',
      __SOURCE__: M.source || '',
      __STAMP__: M.stamp || '',
    };
    Object.entries(repl).forEach(([k, v]) => { tpl = tpl.split(k).join(v); });

    // 浏览器标签页 / 另存为默认名走 <title>：模板里那行是硬编码的，必须换成 META.title
    const escT = (x) => String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    tpl = tpl.replace(/<title>[\s\S]*?<\/title>/, () => `<title>${escT(M.title || '')}</title>`);

    const residue = tpl.match(/__[A-Z0-9_]+__/g);
    if (residue) E(`占位残留 ${[...new Set(residue)].join(' ')}`);

    if (!errs.length) {
      fs.writeFileSync(OUT, tpl, 'utf8');
      console.log(`built ${OUT}  ${Buffer.byteLength(tpl, 'utf8')} bytes`);
      console.log(`figures=${figPack.count} figKB=${Math.round(figPack.bytes / 1024)}`);
      console.log(`sections=${stats.sections} blocks=${stats.blocks} cards=${stats.cards}`
        + ` tables=${stats.tables} timelines=${stats.timelines} mdChars=${stats.chars}`);
      console.log('NEXT: node scripts/prerender-mini.js "' + OUT + '"');
    }
  }
} catch (e) {
  errs.push('解析数据文件失败: ' + e.message);
}

if (errs.length) {
  console.error(`FAIL ${errs.length} 项，未生成文件：`);
  errs.forEach(m => console.error('  ✗ ' + m));
  process.exit(1);
}
