// 浏览器内「渲染真值」对比度审计：逐元素取实际计算色，向上合成所有半透明底色，
// 报出所有 <4.5 的文字/底色对。
//
// 为什么不能只靠 verify.py:check_theme_contrast：那条只读各主题块里的字面 hex，
// 看不见 (a) 内联 style="background:#…" 写死的浅色、(b) 祖先链上的 rgba 叠加、
// (c) 某个选择器实际引用的是哪个 token。实测靠这段抓到过 1.19:1 的 chip（内联浅底
// + 主题浅字）和 119 处 3.32–3.66:1 的小字标签——token 级门禁全部放行。
//
// 用法（browser_exec）：把整个文件读进字符串，交给 js(<content>)，返回值是 JSON 字符串。
//   cd "$LOCALAPPDATA/hermes/skills/paper-annotated-reader" && cat scripts/contrast-audit.js
//   然后在浏览器里 js(<上面的内容>)，打开 file:// 交付件后执行；脚本自己会循环三档主题。
// 期望输出：{"light":{"bad":0,...},"sepia":{"bad":0,...},"dark":{"bad":0,...}}
// bad > 0 时同时给出最差的一处 class 与 cr 值，直接回去改那个选择器。
// 注意：11px@600 的小字标签不适用大字号 3.0 门槛，统一按 4.5 判。
(() => {
  const lum = c => {
    const [r, g, b] = c.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const parse = s => {
    const m = s.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map(Number);
    return { rgb: p.slice(0, 3), a: p.length > 3 ? p[3] : 1 };
  };
  const blend = (fg, bg) => fg.rgb.map((v, i) => Math.round(v * fg.a + bg[i] * (1 - fg.a)));
  // 有效底色：从元素往上收所有 a>0 的背景，再以 body 底色为基，从最外层往下合成
  const effBg = el => {
    let n = el, st = [];
    while (n && n !== document.documentElement) {
      const c = parse(getComputedStyle(n).backgroundColor);
      if (c && c.a > 0) st.push(c);
      n = n.parentElement;
    }
    st.push(parse(getComputedStyle(document.body).backgroundColor));
    let base = [255, 255, 255];
    for (let i = st.length - 1; i >= 0; i--) base = blend(st[i], base);
    return base;
  };
  const cr = (a, b) => {
    const l1 = lum(a), l2 = lum(b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };
  const audit = () => {
    let bad = 0, min = { cr: 99 };
    document.querySelectorAll('p,li,h1,h2,h3,h4,span,div,td,th,figcaption,b,em,i,small,button,label').forEach(el => {
      const t = (el.textContent || '').trim();
      if (!t) return;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const fg = parse(cs.color);
      if (!fg) return;
      const bg = effBg(el);
      const r = cr(blend(fg, bg), bg);
      if (r < min.cr) min = { cr: +r.toFixed(2), cls: (el.className || el.tagName).toString().slice(0, 26), color: cs.color };
      if (r < 4.5) bad++;
    });
    return { bad, min };
  };
  const res = {};
  for (const th of ['light', 'sepia', 'dark']) {
    if (th === 'light') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', th);
    res[th] = audit();
  }
  document.documentElement.removeAttribute('data-theme');
  return JSON.stringify(res);
})()
