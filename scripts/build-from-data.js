#!/usr/bin/env node
/*
 * 模板 + 数据文件 → 待预渲染 html
 *
 * 用法: node build-from-data.js <data.js> <out.html>
 *
 * 数据文件契约（最小样例见 templates/example-data.js）：
 *   const MODE = 'bilingual' | 'zh'
 *   const META = {'__PAPER_TITLE_CN__': '…'}   13 个占位必须齐全且非空
 *   const DATA = [{id,title,en?,blocks:[{id,src?,en?,zh?,fn,role,note,alt?,calc?,stop?}],stop?}]
 *   const PREQ = [{q,anchor}]                  3–5 条，anchor 指向 blocks[].id
 *   const FIGS = {key:{file,alt,cap,note?}}     可选；file 相对数据文件目录，build 内联成 data URI
 *   blocks[].fig = 'key'                       该段之后整幅插图
 *
 * 校验失败直接退出，不生成半成品；错误一次列全，定位到节/段 id。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [DATA_PATH, OUT] = process.argv.slice(2);
if (!DATA_PATH || !OUT) {
  console.error('usage: node build-from-data.js <data.js> <out.html>');
  process.exit(1);
}
const TPL = path.join(__dirname, '..', 'templates', 'annotated-reader.html');
const PLACEHOLDERS = [
  '__PAPER_TITLE_CN__', '__COURSE__', '__SOURCE_LINE__', '__PAPER_TITLE_EN__', '__AUTHORS__',
  '__DS1__', '__DS2__', '__DS3__', '__DS4__', '__DS5__', '__ONE_LINER__', '__STRONG__', '__WEAK__',
];
const COLORS = new Set(['y', 'r', 'b', 'g', 'p']);
// 只有这些占位允许留空：留空时 build 会把对应元素整块剥掉（中文单语模式不写英文名）
const OPTIONAL = new Set(['__PAPER_TITLE_EN__']);

function loadData(file) {
  const src = fs.readFileSync(file, 'utf8');
  if (/<\/script/i.test(src)) throw new Error('数据文件里不能出现 </script');
  const ctx = vm.createContext({});
  vm.runInContext(
    src + '\n;globalThis.__o = {MODE: typeof MODE === "string" ? MODE : "bilingual",'
      + ' DATA: typeof DATA === "undefined" ? [] : DATA,'
      + ' PREQ: typeof PREQ === "undefined" ? [] : PREQ,'
      + ' META: typeof META === "undefined" ? {} : META,'
      + ' FIGS: typeof FIGS === "undefined" ? {} : FIGS};',
    ctx,
    { filename: file }
  );
  return ctx.__o;
}

const errs = [];
const warn = [];
const E = m => errs.push(m);

function checkMarks(text, where) {
  const all = [...text.matchAll(/<mark\b([^>]*)>/g)];
  all.forEach(m => {
    const cls = (m[1].match(/class="([^"]*)"/) || [])[1] || '';
    if (!COLORS.has(cls)) E(`${where}: <mark class="${cls}"> 不在五色 y/r/b/g/p 内`);
  });
  return all.length;
}

function validate(d) {
  if (!['bilingual', 'zh'].includes(d.MODE)) E(`MODE 必须是 'bilingual' 或 'zh'，当前 ${JSON.stringify(d.MODE)}`);

  PLACEHOLDERS.forEach(k => {
    const v = d.META[k];
    if (typeof v !== 'string' || (!v.trim() && !OPTIONAL.has(k))) E(`META 缺少占位 ${k}（或值为空）`);
    else if (/__[A-Z0-9_]+__/.test(v)) E(`META${k} 的值里又含 __占位__：${v}`);
  });
  // META 多余键与 fn 长度属 WARN 层，口径统一在 verify.py

  if (!Array.isArray(d.DATA) || !d.DATA.length) { E('DATA 为空'); return; }
  const blockIds = [];
  let nBlocks = 0, nStops = 0, markTotal = 0, altCount = 0;

  d.DATA.forEach((sec, si) => {
    const sw = `第${si + 1}节(${sec.id || '无id'})`;
    if (!sec.id || !/^s-[a-z0-9-]+$/.test(sec.id)) E(`${sw}: 节 id 必须是 s-xxx（小写字母数字连字符）`);
    if (!sec.title || !String(sec.title).trim()) E(`${sw}: 缺 title`);
    if (!Array.isArray(sec.blocks) || !sec.blocks.length) { E(`${sw}: blocks 为空`); return; }

    sec.blocks.forEach((b, bi) => {
      const bw = `${sw}[${bi + 1}]${b.id ? '(' + b.id + ')' : ''}`;
      if (!b.id || !/^[a-z0-9-]+$/.test(b.id)) E(`${bw}: 段 id 必须小写字母数字连字符（如 abs-2）`);
      else if (blockIds.includes(b.id)) E(`${bw}: 段 id 重复`);
      else blockIds.push(b.id);
      nBlocks++;

      let marks = 0;
      if (d.MODE === 'zh') {
        if (!b.src || !String(b.src).trim()) E(`${bw}: 中文单语模式必须给 src（带五色高亮的原文）`);
        else marks = checkMarks(String(b.src), bw + '.src');
      } else {
        if (!b.en || !String(b.en).trim()) E(`${bw}: 双语模式必须给 en`);
        else marks = checkMarks(String(b.en), bw + '.en');
        if (!b.zh || !String(b.zh).trim()) E(`${bw}: 双语模式必须给 zh 译文`);
        else if (/<mark\b/.test(String(b.zh))) E(`${bw}: zh 译文里不能加高亮`);
      }
      // 只判结构硬限；目标区间属可校准阈值，真源在 verify.py 的 MARK_TARGET
      if (marks < 2) E(`${bw}: 只标了 ${marks} 处高亮，低于硬限 2`);
      if (marks > 7) E(`${bw}: 标了 ${marks} 处高亮，超过硬限 7`);
      markTotal += marks;

      ['fn', 'role', 'note'].forEach(k => {
        if (!b[k] || !String(b[k]).trim()) E(`${bw}: 缺 ${k}`);
      });
      if (b.alt) altCount++;
      if (b.calc && typeof b.calc !== 'string') E(`${bw}: calc 必须是算式字符串`);

      if (b.stop) {
        nStops++;
        if (!b.stop.q || !b.stop.a) E(`${bw}: stop 必须同时有 q 和 a`);
      }
    });

    if (sec.stop) {
      nStops++;
      if (!sec.stop.q || !sec.stop.a) E(`${sw}: sec.stop 必须同时有 q 和 a`);
    }
  });

  if (!Array.isArray(d.PREQ)) E('PREQ 必须是数组');
  else {
    if (d.PREQ.length < 3 || d.PREQ.length > 5) E(`PREQ 必须 3–5 条，当前 ${d.PREQ.length}`);
    d.PREQ.forEach((p, i) => {
      if (!p.q || !String(p.q).trim()) E(`PREQ[${i + 1}]: 缺 q`);
      if (!p.anchor) E(`PREQ[${i + 1}]: 缺 anchor（指向 blocks[].id）`);
      else if (!blockIds.includes(p.anchor)) E(`PREQ[${i + 1}]: anchor「${p.anchor}」在 DATA 里找不到对应段`);
    });
  }

  const altSections = new Set();
  d.DATA.forEach((sec, si) => { if (sec.blocks.some(b => b.alt)) altSections.add(si); });
  const figKeys = d.FIGS && typeof d.FIGS === 'object' ? Object.keys(d.FIGS) : [];
  d.DATA.forEach(sec => sec.blocks.forEach(bl => {
    if (bl.fig && !figKeys.includes(bl.fig)) E(`段 ${bl.id}: fig「${bl.fig}」在 FIGS 里不存在`);
  }));
  if (figKeys.length && !d.DATA.some(s => s.blocks.some(bl => bl.fig))) E('FIGS 有定义但没有任何段引用');
  // 预算 / 停读点 / alt 覆盖属 WARN 层，口径统一在 verify.py，build 不重复告警

  return { nBlocks, nStops, markTotal, altCount, altSections: altSections.size, blockIds };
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
    if (!f.file) { E(`FIGS.${k} 缺 file`); continue; }
    if (!String(f.alt || '').trim()) E(`FIGS.${k} 缺 alt（无障碍与门禁都要）`);
    if (!String(f.cap || '').trim()) E(`FIGS.${k} 缺 cap（图注）`);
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
  const stats = validate(d);
  if (!errs.length) {
    let tpl = fs.readFileSync(TPL, 'utf8');
    const src = fs.readFileSync(DATA_PATH, 'utf8').trim();
    const figPack = errs.length ? { js: '', count: 0, bytes: 0 } : loadFigs(d);
    tpl = tpl.replace(/<script id="data-src">[\s\S]*?<\/script>/,
      () => `<script id="data-src">\n${src}\n${figPack.js}\n</script>`);
    Object.entries(d.META).forEach(([k, v]) => { tpl = tpl.split(k).join(v); });

    // <title> 在模板里是硬编码的（"PAPER · 双栏批注"），浏览器标签页会照抄它；换成论文标题
    const escT = (x) => String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    tpl = tpl.replace(/<title>[\s\S]*?<\/title>/, () => `<title>${escT(d.META['__PAPER_TITLE_CN__'] || '')}</title>`);
    // 留空的可选占位：连同承载它的元素一起剥掉，不留空 <p>/<span>
    if (!String(d.META['__PAPER_TITLE_EN__'] || '').trim()) {
      tpl = tpl.replace(/<p class="title-en">\s*<\/p>/, '');
    }
    tpl = tpl.replace(/data-lang="[^"]*"/, () => `data-lang="${d.MODE}"`);

    const residue = tpl.match(/__[A-Z0-9]+__/g);
    if (residue) {
      errs.push(`占位残留 ${[...new Set(residue)].join(' ')}（模板里有但 META 没给）`);
    } else if (!errs.length) {
      fs.writeFileSync(OUT, tpl, 'utf8');
      console.log(`built ${OUT}  ${Buffer.byteLength(tpl, 'utf8')} bytes  lang=${d.MODE}`);
      console.log(`figures=${figPack.count} figBytes=${Math.round(figPack.bytes/1024)}KB`);
      console.log(`sections=${d.DATA.length} blocks=${stats.nBlocks} stops=${stats.nStops} marks=${stats.markTotal} alt=${stats.altCount} altSections=${stats.altSections}`);
      if (warn.length) warn.forEach(w => console.log('WARN ' + w));
      console.log('NEXT: node scripts/prerender.js "' + OUT + '"');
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
